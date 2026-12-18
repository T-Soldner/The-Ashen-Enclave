"""Read-only eligibility for recurring four-miss Reserve transfers."""
import datetime as dt

from attendance import holiday_dates
from promotions import RANKS, is_protected

RESERVE_ROLE = 1477486340030333098


def preview(db, guild, discord_members):
    """Require four finalized, unexcused main operation misses."""
    operations = [op for (op,) in db.execute(
        "SELECT operation FROM finalized_operations WHERE guild_id=? AND operation LIKE '%:main' "
        "ORDER BY operation DESC", (str(guild),))]
    if not operations:
        return []
    holidays = {str(day) for day in holiday_dates(
        db, dt.date.fromisoformat(operations[-1][:10]), dt.date.fromisoformat(operations[0][:10]))}
    latest = [op for op in operations if op[:10] not in holidays][:4]
    ranks = {rank["role"] for rank in RANKS}
    loas = db.execute(
        "SELECT member_id,start_date,end_date FROM loa_messages WHERE status IN ('accepted','pending')").fetchall()
    candidates = []
    for uid, name, role_ids in discord_members:
        uid, roles = str(uid), set(role_ids)
        if not roles & ranks or RESERVE_ROLE in roles or is_protected(uid, name, roles):
            continue
        if len(latest) != 4:
            continue
        if any((who is None or str(who) == uid) and
               any(not first or not last or first <= op[:10] <= last for op in latest)
               for who, first, last in loas):
            continue
        credits = dict(db.execute(
            "SELECT operation,status FROM operation_credits WHERE guild_id=? AND discord_id=? "
            "AND operation IN (?,?,?,?)", (str(guild), uid, *latest)))
        if all(credits.get(op) == "missed" for op in latest):
            candidates.append((uid, name, "four confirmed main-op misses"))
    return sorted(candidates, key=lambda row: (row[1].casefold(), row[0]))
