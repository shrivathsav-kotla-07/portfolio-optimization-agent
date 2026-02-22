import QuantLib as ql

def modified_duration(face, coupon, maturity, yield_rate):
    face = float(face)
    coupon = float(coupon)
    yield_rate = float(yield_rate)

    today = ql.Date.todaysDate()
    ql.Settings.instance().evaluationDate = today

    maturity_date = today + int(365 * maturity)

    schedule = ql.Schedule(
        today,
        maturity_date,
        ql.Period(ql.Annual),
        ql.NullCalendar(),
        ql.Unadjusted,
        ql.Unadjusted,
        ql.DateGeneration.Forward,
        False
    )

    day_count = ql.ActualActual(ql.ActualActual.ISDA)

    bond = ql.FixedRateBond(
        0,
        face,
        schedule,
        [coupon],   # now guaranteed clean
        day_count
    )

    ytm = ql.InterestRate(
        yield_rate,
        day_count,
        ql.Compounded,
        ql.Annual
    )

    return ql.BondFunctions.duration(
        bond, ytm, ql.Duration.Modified
    )
