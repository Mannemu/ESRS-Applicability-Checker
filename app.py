import streamlit as st

st.set_page_config(
    page_title="ESRS Applicability Checker",
    page_icon="✅",
    layout="centered",
)

FREE_APP_NAME = "ESRS Applicability Checker"
PAID_APP_NAME = "Supplier ESRS Response Export"
PAID_APP_LINK = ""  # Add Fortnox listing URL later


def sek_to_eur(sek: float, fx: float = 11.0) -> float:
    return sek / fx


def decision_logic(employees, turnover_eur, balance_eur, in_group, customer_requests):
    t_emp = employees >= 250
    t_turn = turnover_eur >= 40_000_000
    t_bal = balance_eur >= 20_000_000

    size_hits = sum([t_emp, t_turn, t_bal])

    if size_hits >= 2:
        return (
            "ESRS mandatory (CSRD scope)",
            "Based on your size and financial information, your company is likely within the scope of CSRD and required to report under ESRS.",
            [
                "Start preparing structured ESRS data",
                "Align accounting data with sustainability reporting needs",
            ],
            "D",
        )

    if in_group:
        return (
            "ESRS required at group level",
            "Even if your local entity is small, your group structure may require ESRS reporting at parent or consolidated level.",
            [
                "Coordinate with your group finance/audit team",
                "Prepare local data in a structured way",
            ],
            "C",
        )

    if customer_requests:
        return (
            "ESRS recommended (market-driven)",
            "Your customers are requesting sustainability or ESRS-related data. Even if you are not legally required to report, having structured data will save time and reduce risk.",
            [
                "Prepare supplier and accounting-based data",
                "Respond consistently to questionnaires",
            ],
            "B",
        )

    return (
        "ESRS not required (yet)",
        "Based on your answers, ESRS reporting is not currently mandatory. However, requirements may change over time as your business grows.",
        [
            "Monitor thresholds",
            "Prepare early if your business grows",
        ],
        "A",
    )


def recommendation_for_bucket(bucket):
    if bucket in ("B", "C", "D"):
        return {
            "title": "Next step: generate a supplier response export",
            "body": (
                "If you receive sustainability or ESRS questionnaires, the fastest win is often "
                "a clean supplier spend summary based on your accounting data."
            ),
            "cta": f"Open {PAID_APP_NAME}",
        }
    return None


st.title("Do ESRS rules apply to your company?")
st.write(
    "This free check helps you understand whether ESRS (European Sustainability Reporting Standards) apply to your business, "
    "and what is practically expected of you today.\n\n"
    "The check takes about 2 minutes and uses high-level company information only."
)

with st.expander("Important note", expanded=False):
    st.write(
        "This tool provides general guidance only and does not constitute legal advice. "
        "Final ESRS obligations should be confirmed with auditors or advisors."
    )

st.divider()
st.subheader("Answer a few quick questions")

country = st.selectbox("Which country is your company primarily operating in?", ["Sweden", "Other"])
legal_form = st.selectbox("What is your company’s legal form?", ["Limited company (AB)", "Other"])

emp_band = st.radio(
    "Approximately how many employees does your company have?",
    ["0–9", "10–49", "50–249", "250+"],
    horizontal=True,
)

employees_map = {"0–9": 9, "10–49": 49, "50–249": 249, "250+": 250}
employees = employees_map[emp_band]

turnover_band = st.radio(
    "What is your approximate annual turnover?",
    ["< 40 MSEK", "40–400 MSEK", "> 400 MSEK"],
    horizontal=True,
)

turnover_sek_map = {
    "< 40 MSEK": 39_000_000,
    "40–400 MSEK": 40_000_000,
    "> 400 MSEK": 401_000_000,
}
turnover_sek = turnover_sek_map[turnover_band]

balance_band = st.radio(
    "What is your approximate balance sheet total?",
    ["< 200 MSEK", "≥ 200 MSEK"],
    horizontal=True,
)

balance_sek_map = {"< 200 MSEK": 199_000_000, "≥ 200 MSEK": 200_000_000}
balance_sek = balance_sek_map[balance_band]

in_group = st.radio("Is your company part of a corporate group?", ["No", "Yes"], horizontal=True) == "Yes"
customer_requests = st.radio(
    "Do your customers request sustainability or ESRS-related information from you?",
    ["No", "Yes"],
    horizontal=True,
) == "Yes"

st.divider()

if st.button("Get result", type="primary"):
    turnover_eur = sek_to_eur(turnover_sek)
    balance_eur = sek_to_eur(balance_sek)

    category, explanation, next_steps, bucket = decision_logic(
        employees, turnover_eur, balance_eur, in_group, customer_requests
    )

    st.success(category)
    st.write(explanation)

    st.subheader("Recommended next steps")
    for step in next_steps:
        st.write(f"• {step}")

    rec = recommendation_for_bucket(bucket)
    if rec:
        st.divider()
        st.subheader(rec["title"])
        st.write(rec["body"])

        if PAID_APP_LINK:
            st.link_button(rec["cta"], PAID_APP_LINK)
        else:
            st.info(
                f"{PAID_APP_NAME} is not published yet. Once live, this button will open the Fortnox listing."
            )

    st.divider()
    st.caption(
        "Disclaimer: This tool provides general guidance only and does not constitute legal advice. "
        "Final ESRS obligations should be confirmed with auditors or advisors."
    )
