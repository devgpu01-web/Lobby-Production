"""Fills a TEST database with realistic history so you can try every screen.
   python manage.py demo_data            (100 gamers, 30 days)
   python manage.py demo_data --reset    (remove demo data, rebuild)
   python manage.py demo_data --clear    (remove demo data only)"""
import random
from datetime import datetime, time, timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from core.models import *

FIRST = "Aarav Vivaan Aditya Arjun Reyansh Krish Ishaan Rohan Kabir Dev Rahul Karan Nikhil Siddharth Harsh Yash Manav Tanmay Parth Jay Riya Ananya Diya Isha Kavya Meera Neha Priya Sana Tara Zoya Aisha Pooja Simran Nisha Rhea Anika Mira Naina".split()
LAST = "Shah Patel Mehta Desai Joshi Trivedi Pandya Parekh Thakkar Amin Modi Sharma Verma Gupta Singh Khan Iyer Nair Reddy Bhatt".split()
TAGS = {"PS5": ["PS5/FIFA", "PS5/GTA", "PS5/Tekken"], "PC": ["PC/Valorant", "PC/CS2"], "VR": ["VR"], "TABLE": ["Snooker"]}
Q2 = Decimal("0.01")

class Command(BaseCommand):
    help = __doc__
    def add_arguments(self, p):
        p.add_argument("--gamers", type=int, default=100); p.add_argument("--days", type=int, default=30); p.add_argument("--seed", type=int, default=7)
        p.add_argument("--reset", action="store_true"); p.add_argument("--clear", action="store_true"); p.add_argument("--force", action="store_true")

    def clear(self):
        demo = GamerWallet.objects.filter(notes__startswith="[demo]"); sess = GamingSession.objects.filter(wallet__in=demo)
        Payment.objects.filter(session__in=sess).delete(); sess.delete(); PackSale.objects.filter(gamer__in=demo).delete()
        AuditLog.objects.filter(reason__startswith="[demo]").delete(); demo.delete()

    @transaction.atomic
    def handle(self, *a, **o):
        if o["reset"] or o["clear"]:
            self.clear(); self.stdout.write("Demo data removed.")
            if o["clear"]: return
        if GamerWallet.objects.filter(notes__startswith="[demo]").exists(): raise CommandError("Demo data already exists. Use --reset to rebuild.")
        if GamingSession.objects.exclude(wallet__notes__startswith="[demo]").exists() and not o["force"]:
            raise CommandError("This database has real sessions. Demo data is for test databases. Use --force to add anyway.")
        user = User.objects.filter(is_superuser=False, is_active=True).first() or User.objects.filter(is_superuser=True).first()
        if not user: raise CommandError("Create the owner account first: open the app, finish the setup page, then run this again.")
        call_command("seed", no_users=True)
        rnd = random.Random(o["seed"]); now = timezone.now(); tz = timezone.get_current_timezone(); today = timezone.localdate(); days = o["days"]
        at = lambda day, h=0, m=0: timezone.make_aware(datetime.combine(day, time(h, m)), tz)
        rules = {(r.kind, r.players): r.hourly_rate for r in PricingRule.objects.all()}
        stations = list(Station.objects.filter(active=True)); snacks = list(SnackItem.objects.filter(active=True)); packs = list(Pack.objects.filter(active=True))
        used = set(); gamers = []
        for _ in range(o["gamers"]):
            while True:
                ph = "60000" + str(rnd.randint(0, 99999)).zfill(5)
                if ph not in used: used.add(ph); break
            kind = rnd.choices(["PS5", "PC", "VR", "TABLE"], [45, 35, 8, 12])[0]; first = rnd.randint(0, days + 60)
            g = GamerWallet.objects.create(phone=ph, name=f"{rnd.choice(FIRST)} {rnd.choice(LAST)}", tag=rnd.choice(TAGS[kind]), minutes=rnd.choice([0, 0, 0, 60, 120, 300]),
                notes="[demo] " + rnd.choice(["Regular", "Brings friends", "Weekend player", "Student", "Prefers evenings", "Tournament fan"]), marketing_ok=rnd.random() > .12, created_at=now - timedelta(days=first))
            g.kind, g.w, g.first = kind, rnd.choice([1, 1, 2, 3, 6]), first
            g.churn = rnd.randint(16, max(17, days)) if rnd.random() < .15 else 0   # played last `churn` days ago
            gamers.append(g)
        audits = []
        def audit(ts, st, action, old="", new="", reason=""):
            AuditLog.objects.create(timestamp=ts, user=user, station=st, action=action, old_value=old, new_value=new, reason="[demo] " + reason)
        def pick(st, ago):
            pool = [g for g in gamers if g.first >= ago >= g.churn] or gamers
            same = [g for g in pool if g.kind == st.kind]
            if same and rnd.random() < .7: pool = same
            return rnd.choices(pool, weights=[g.w for g in pool])[0]
        def add_snacks(s):
            for it in rnd.sample(snacks, rnd.choice([0, 0, 1, 1, 2, 3])): SessionSnack.objects.create(session=s, item=it, qty=rnd.randint(1, 2))
        def players_for(kind):
            opts = [p for p in range(1, 5) if (kind, p) in rules]
            return rnd.choices(opts, [4, 5, 2, 1][:len(opts)])[0]
        def closed(st, g, start, ago):
            kind = st.kind; pl = players_for(kind); fixed = rnd.random() < .85
            if fixed:
                mins = rnd.choice([30, 60, 60, 90, 120]); exp = start + timedelta(minutes=mins)
                if rnd.random() < .2: exp += timedelta(minutes=30)
                end = exp + timedelta(minutes=rnd.randint(1, 10)) if rnd.random() < .15 else exp
            else: exp = None; end = start + timedelta(minutes=rnd.randint(25, 150))
            cancel = rnd.random() < .03
            if cancel: end = start + timedelta(minutes=rnd.randint(3, 10))
            s = GamingSession.objects.create(station=st, mode="FIXED" if fixed else "OPEN", players=pl, hourly_rate=rules[(kind, pl)], started_at=start, expected_end_at=exp, ended_at=end, status="cancelled" if cancel else "closed", wallet=g)
            if cancel: audit(end, st.code, "CANCEL", f"{s.billed_minutes()}m", "0", "customer left"); return s
            add_snacks(s); gross = s.time_charge() + s.snack_total()
            if rnd.random() < .04:
                s.discount = min(Decimal(rnd.choice([20, 30, 50])), gross); s.save(); audit(end, st.code, "DISCOUNT", "₹0", f"₹{s.discount}", "regular customer")
            total = s.total(); wal = Decimal("0")
            if g.minutes > 0 and rnd.random() < .6:
                wm = min(g.minutes, s.billed_minutes()); wal = min((s.hourly_rate * wm / 60).quantize(Q2), total); g.minutes -= wm
            rest = total - wal; r = rnd.random(); cash = rest if r < .45 else Decimal("0") if r < .85 else (rest / 2).quantize(Q2); upi = rest - cash
            for m, amt in (("CASH", cash), ("UPI", upi), ("WALLET", wal)):
                if amt > 0: Payment.objects.create(session=s, method=m, amount=amt, created_at=end)
            return s
        live = []
        if days >= 0:
            free = [s for s in stations if not s.sessions.filter(status="running").exists()]; live = rnd.sample(free, min(4, len(free)))
        for ago in range(days, -1, -1):
            day = today - timedelta(days=ago); busy = .8 if day.weekday() >= 5 else .55
            for _ in range(rnd.choice([0, 0, 1, 1, 2])):
                g = rnd.choice([x for x in gamers if x.first >= ago >= x.churn] or gamers); pk = rnd.choice(packs); g.minutes += pk.minutes
                PackSale.objects.create(gamer=g, pack_name=pk.name, minutes=pk.minutes, price=pk.price, method=rnd.choice(["CASH", "UPI"]), sold_by=user, created_at=at(day, rnd.randint(11, 21), rnd.randint(0, 59)))
            for st in stations:
                cursor = at(day, 11) + timedelta(minutes=rnd.randint(0, 90)); limit = at(day, 23, 30)
                if ago == 0: limit = min(limit, now - timedelta(minutes=140 if st in live else 5))
                while cursor < limit:
                    if rnd.random() > busy: cursor += timedelta(minutes=rnd.randint(20, 70)); continue
                    s = closed(st, pick(st, ago), cursor, ago); cursor = s.ended_at + timedelta(minutes=rnd.randint(5, 40))
        for st, (mode, rem, plan) in zip(live, [("FIXED", 35, 60), ("FIXED", 3, 60), ("FIXED", -4, 90), ("OPEN", 0, 0)]):
            g = pick(st, 0); pl = players_for(st.kind)
            if mode == "FIXED": exp = now + timedelta(minutes=rem); start = exp - timedelta(minutes=plan)
            else: exp = None; start = now - timedelta(minutes=47)
            s = GamingSession.objects.create(station=st, mode=mode, players=pl, hourly_rate=rules[(st.kind, pl)], started_at=start, expected_end_at=exp, status="running", wallet=g); add_snacks(s)
        for _ in range(3): audit(now - timedelta(hours=rnd.randint(1, 200)), rnd.choice(stations).code, "PIN_FAILED", reason="adjust")
        for g in gamers: g.save(update_fields=["minutes"])
        done = GamingSession.objects.filter(wallet__notes__startswith="[demo]", status="closed")
        rev = Payment.objects.filter(session__in=done).exclude(method="WALLET").aggregate(t=Sum("amount"))["t"] or 0
        self.stdout.write(self.style.SUCCESS(f"Demo data ready: {len(gamers)} gamers, {done.count()} completed sessions, {len(live)} running now, cash+UPI ₹{rev}. Phone numbers are fake; don't tap WhatsApp links."))
