"""
Interactive RACIE Voting App — Softlines Roles & Responsibilities
Participants can vote on each cell and see live agreement/disagreement.

Usage:
    pip install streamlit
    streamlit run raci_app.py --server.headless true
"""

import streamlit as st
import json
import os
from datetime import datetime

# ── RACIE Data from "Expanded RACIE - UPDATED" tab ───────────

CORE_ROLES = ["AVS", "VM", "VC", "ISM", "Finance", "MVM", "TL"]
RACI_OPTIONS = ["(agree)", "R", "A", "C", "I", "E", "RA", "RAE", "RI", "CE", "(blank)"]

RACI_DATA = [
    # ── External Reporting (3) ──
    {"bucket": "External Reporting", "task": "Manage customized vendor reporting and present in forums with KAM",
     "current": {"AVS": "A", "VM": "I", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "External Reporting", "task": "Own external metric deep-dives",
     "current": {"AVS": "RA", "VM": "", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "External Reporting", "task": "Provide strategic vendor insights to Sr vendor stakeholders",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    # ── Catalog Management (3) ──
    {"bucket": "Catalog Management", "task": "Own end-to-end catalog accuracy including item setup, images, and content",
     "current": {"AVS": "RA", "VM": "", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Catalog Management", "task": "Drive catalog improvement initiatives",
     "current": {"AVS": "RA", "VM": "", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Catalog Management", "task": "Approve cost/pricing-related catalog changes",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "I", "TL": ""}},
    # ── Vendor Communication and Training (3) ──
    {"bucket": "Vendor Communication and Training", "task": "Own vendor email management, weekly calls, and coordinate operational requests",
     "current": {"AVS": "RA", "VM": "I", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": "I"}},
    {"bucket": "Vendor Communication and Training", "task": "Train and upskill vendors on tools and processes",
     "current": {"AVS": "RA", "VM": "I", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": "I"}},
    {"bucket": "Vendor Communication and Training", "task": "Manage vendor onboarding (operational)",
     "current": {"AVS": "RA", "VM": "I", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": "I"}},
    # ── Pricing (4) ──
    {"bucket": "Pricing", "task": "Own pricing strategy and decisions",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Pricing", "task": "Negotiate cost prices with vendors",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Pricing", "task": "Action inaccurate prices/CMT",
     "current": {"AVS": "RA", "VM": "I", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Pricing", "task": "Ensure pricing competitiveness",
     "current": {"AVS": "R", "VM": "A", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    # ── Profitability (4) ──
    {"bucket": "Profitability", "task": "Own cohort P&L and profitability management",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "I", "MVM": "I", "TL": ""}},
    {"bucket": "Profitability", "task": "Drive margin improvement initiatives (not commercial negotiations)",
     "current": {"AVS": "R", "VM": "A", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": "I"}},
    {"bucket": "Profitability", "task": "Support profitability tracking and reporting",
     "current": {"AVS": "R", "VM": "A", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Profitability", "task": "Manage vendor funding and investments",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    # ── Contracts and Negotiations (3) ──
    {"bucket": "Contracts and Negotiations", "task": "Sign and execute vendor contracts and trading agreements",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "I", "TL": "I"}},
    {"bucket": "Contracts and Negotiations", "task": "Negotiate vendor terms including funding and investments",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "E", "TL": "I"}},
    {"bucket": "Contracts and Negotiations", "task": "Own top-to-top vendor relationship management",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "C", "TL": "I"}},
    # ── Selection / Ranging (4) ──
    {"bucket": "Selection (Ranging & Selection Strategy)", "task": "Identify selection gaps, drive to unlock existing brand holdout selection",
     "current": {"AVS": "RA", "VM": "RAE", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": "I"}},
    {"bucket": "Selection (Ranging & Selection Strategy)", "task": "Manage catalogs",
     "current": {"AVS": "RA", "VM": "", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": "I"}},
    {"bucket": "Selection (Ranging & Selection Strategy)", "task": "Own category ranging strategy",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Selection (Ranging & Selection Strategy)", "task": "Negotiate holdout brands",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "E", "TL": ""}},
    # ── Promotions (2) ──
    {"bucket": "Promotions", "task": "Execute promotional deals and forecasting",
     "current": {"AVS": "RA", "VM": "C", "VC": "", "ISM": "", "Finance": "I", "MVM": "", "TL": ""}},
    {"bucket": "Promotions", "task": "Source and negotiate promotional funding",
     "current": {"AVS": "RI", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    # ── Operations/Inventory Management (3) ──
    {"bucket": "Operations/Inventory Management", "task": "Report and investigate operational issues, forecast tracking, and audit inventory",
     "current": {"AVS": "RA", "VM": "I", "VC": "RA", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Operations/Inventory Management", "task": "Negotiate deal/new product/bulk buys",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Operations/Inventory Management", "task": "Indent cancellations, return negotiations, ensure communication mechanism",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "I", "Finance": "", "MVM": "E", "TL": "I"}},
    # ── Indent Commitment (2) ──
    {"bucket": "Indent Commitment", "task": "Decide indent budget and manage through Salesforce governance process, seasonal vs. core split",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "C", "Finance": "C", "MVM": "I", "TL": ""}},
    {"bucket": "Indent Commitment", "task": "Allocate indent budget across indent range, decide color and size breakdown",
     "current": {"AVS": "R", "VM": "A", "VC": "", "ISM": "C", "Finance": "", "MVM": "", "TL": ""}},
    # ── Metric Management/Internal Reporting (4) ──
    {"bucket": "Metric Management/Internal Reporting", "task": "Deep-dive metrics and provide recommendations",
     "current": {"AVS": "RA", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Metric Management/Internal Reporting", "task": "Own internal WBR callouts (excl. profitability)",
     "current": {"AVS": "RA", "VM": "I", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Metric Management/Internal Reporting", "task": "Own profitability-related metric callouts",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Metric Management/Internal Reporting", "task": "MFR/MBR commentary",
     "current": {"AVS": "I", "VM": "RA", "VC": "", "ISM": "", "Finance": "I", "MVM": "I", "TL": ""}},
    # ── Business Planning (2) ──
    {"bucket": "Business Planning", "task": "Own category business plans and strategy",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "I", "TL": ""}},
    {"bucket": "Business Planning", "task": "Lead JBP/AVN planning processes",
     "current": {"AVS": "C", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "I", "TL": "I"}},
    # ── Advertising & Marketing (3) ──
    {"bucket": "Advertising & Marketing", "task": "Set advertising business objectives",
     "current": {"AVS": "", "VM": "RA", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Advertising & Marketing", "task": "Support advertising campaigns guidance and monitor advertising readiness and performance",
     "current": {"AVS": "RA", "VM": "E", "VC": "", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
    {"bucket": "Advertising & Marketing", "task": "Coordinate marketing plans with vendors",
     "current": {"AVS": "RA", "VM": "", "VC": "R", "ISM": "", "Finance": "", "MVM": "", "TL": ""}},
]

# ── Team assignments: 13 buckets distributed across 4 teams ──
BUCKET_TEAMS = {
    "External Reporting": 1,
    "Catalog Management": 1,
    "Vendor Communication and Training": 1,
    "Pricing": 2,
    "Profitability": 2,
    "Contracts and Negotiations": 2,
    "Selection (Ranging & Selection Strategy)": 2,
    "Promotions": 3,
    "Operations/Inventory Management": 3,
    "Indent Commitment": 3,
    "Metric Management/Internal Reporting": 4,
    "Business Planning": 4,
    "Advertising & Marketing": 4,
}

VOTES_FILE = "raci_votes.json"


def load_votes():
    if os.path.exists(VOTES_FILE):
        with open(VOTES_FILE, "r") as f:
            return json.load(f)
    return {}


def save_votes(votes):
    with open(VOTES_FILE, "w") as f:
        json.dump(votes, f, indent=2)


# ── Streamlit App ─────────────────────────────────────────────

st.set_page_config(page_title="SL RACIE Voting", page_icon="📋", layout="wide")

st.title("📋 Softlines RACIE — Interactive Feedback")
st.caption("Vote on what you think the RACIE assignment should be. Current assignments shown as defaults.")

participant = st.text_input("Your name (so we can track who voted):", key="participant_name")

if not participant:
    st.warning("Please enter your name above to start voting.")
    st.stop()

votes = load_votes()

tab_vote, tab_results, tab_export = st.tabs(["🗳️ Vote", "📊 Results", "📥 Export"])

with tab_vote:
    st.markdown("**Vote on each cell.** Leave blank if you agree with the current assignment, or select a different value to suggest a change.")

    # Group by bucket
    buckets = {}
    for i, item in enumerate(RACI_DATA):
        buckets.setdefault(item["bucket"], []).append((i, item))

    for bucket, items in buckets.items():
        team_num = BUCKET_TEAMS.get(bucket, "?")
        with st.expander(f"🏷️ Team {team_num} — **{bucket}** ({len(items)} tasks)", expanded=False):
            for idx, item in items:
                st.markdown(f"**{item['task']}**")
                cols = st.columns(len(CORE_ROLES))
                for j, role in enumerate(CORE_ROLES):
                    current = item["current"].get(role, "")
                    key = f"vote_{participant}_{idx}_{role}"
                    with cols[j]:
                        vote = st.selectbox(
                            role,
                            RACI_OPTIONS,
                            index=0,
                            key=key,
                            label_visibility="visible",
                            help=f"Current: **{current or '—'}**"
                        )
                        st.caption(f"Now: {current or '—'}")
                st.divider()

    if st.button("💾 Submit All Votes", type="primary"):
        participant_votes = {}
        for idx, item in enumerate(RACI_DATA):
            for role in CORE_ROLES:
                key = f"vote_{participant}_{idx}_{role}"
                val = st.session_state.get(key, "(agree)")
                if val != "(agree)":
                    cell_key = f"{idx}_{role}"
                    participant_votes[cell_key] = "(blank)" if val == "(blank)" else val

        votes[participant] = {
            "timestamp": datetime.now().isoformat(),
            "votes": participant_votes,
        }
        save_votes(votes)
        st.success(f"Saved {len(participant_votes)} vote(s) for {participant}!")

with tab_results:
    st.subheader("📊 Vote Summary")

    if not votes:
        st.info("No votes yet. Start voting in the Vote tab!")
    else:
        # ── Top-level metrics ──
        col_m1, col_m2, col_m3 = st.columns(3)
        total_changes = sum(len(pdata.get("votes", {})) for pdata in votes.values())
        col_m1.metric("Participants", len(votes))
        col_m2.metric("Total Suggested Changes", total_changes)
        col_m3.metric("Tasks in RACIE", len(RACI_DATA))

        st.markdown("**Who has voted:**")
        for p, pdata in votes.items():
            n_changes = len(pdata.get("votes", {}))
            ts = pdata.get("timestamp", "")[:16].replace("T", " ")
            st.caption(f"✅ **{p}** — {n_changes} change(s) — submitted {ts}")

        st.divider()

        # ── Heatmap table ──
        st.subheader("Disagreement Heatmap")
        st.caption("Cells with → show who suggested a different value.")

        import pandas as pd

        table_rows = []
        for idx, item in enumerate(RACI_DATA):
            row = {
                "Team": BUCKET_TEAMS.get(item["bucket"], "?"),
                "Bucket": item["bucket"],
                "Task": item["task"],
            }
            has_disagreement = False
            for role in CORE_ROLES:
                cell_key = f"{idx}_{role}"
                current = item["current"].get(role, "") or "—"
                parts = []
                for p, pdata in votes.items():
                    v = pdata.get("votes", {}).get(cell_key)
                    if v:
                        val = "—" if v == "(blank)" else v
                        parts.append(f"{p}:{val}")
                if parts:
                    row[role] = f"{current} → {', '.join(parts)}"
                    has_disagreement = True
                else:
                    row[role] = current
            row["_has_disagreement"] = has_disagreement
            table_rows.append(row)

        df = pd.DataFrame(table_rows)

        filter_option = st.radio(
            "Show:", ["Only tasks with disagreements", "All tasks"],
            horizontal=True
        )
        if filter_option == "Only tasks with disagreements":
            df_display = df[df["_has_disagreement"]].drop(columns=["_has_disagreement"])
        else:
            df_display = df.drop(columns=["_has_disagreement"])

        if len(df_display) == 0:
            st.success("Everyone agrees with the current RACIE! 🎉")
        else:
            st.dataframe(
                df_display,
                use_container_width=True,
                hide_index=True,
                height=min(len(df_display) * 40 + 50, 600),
            )

        st.divider()

        # ── Detailed breakdown per cell ──
        st.subheader("Detailed Change Requests")

        bucket_filter = st.selectbox(
            "Filter by bucket:", ["All"] + list(dict.fromkeys(item["bucket"] for item in RACI_DATA))
        )

        for idx, item in enumerate(RACI_DATA):
            if bucket_filter != "All" and item["bucket"] != bucket_filter:
                continue
            for role in CORE_ROLES:
                cell_key = f"{idx}_{role}"
                current = item["current"].get(role, "")
                cell_votes = {}
                for p, pdata in votes.items():
                    v = pdata.get("votes", {}).get(cell_key)
                    if v:
                        actual = "" if v == "(blank)" else v
                        cell_votes.setdefault(actual, []).append(p)
                if cell_votes:
                    suggestions_str = " | ".join(
                        f"**{val or '(blank)'}** ({', '.join(people)})"
                        for val, people in cell_votes.items()
                    )
                    st.markdown(
                        f"- **{item['bucket']}** → {item['task']} → `{role}`: "
                        f"Currently **{current or '—'}** → {suggestions_str}"
                    )

        # ── Admin: Reset votes (Matt only) ──
        if participant.strip().lower() == "matt":
            st.divider()
            st.subheader("🔧 Admin Controls")

            admin_col1, admin_col2 = st.columns(2)

            with admin_col1:
                st.markdown("**Remove individual voter:**")
                voter_to_remove = st.selectbox("Select voter:", [""] + list(votes.keys()), key="remove_voter")
                if st.button("🗑️ Remove this voter's votes") and voter_to_remove:
                    del votes[voter_to_remove]
                    save_votes(votes)
                    st.success(f"Removed all votes from {voter_to_remove}. Refresh to see changes.")
                    st.rerun()

            with admin_col2:
                st.markdown("**Reset all votes:**")
                st.warning("This will permanently delete ALL votes from ALL participants.")
                if st.button("🔴 Reset ALL Votes"):
                    save_votes({})
                    st.success("All votes cleared! Refresh to see changes.")
                    st.rerun()

with tab_export:
    st.subheader("Export Results")

    if votes:
        import csv
        import io

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Team", "Bucket", "Task", "Role", "Current Value", "Voter", "Suggested Value"])

        for idx, item in enumerate(RACI_DATA):
            for role in CORE_ROLES:
                cell_key = f"{idx}_{role}"
                current = item["current"].get(role, "")
                for p, pdata in votes.items():
                    v = pdata.get("votes", {}).get(cell_key)
                    if v:
                        writer.writerow([
                            BUCKET_TEAMS.get(item["bucket"], "?"),
                            item["bucket"], item["task"],
                            role, current, p, "" if v == "(blank)" else v
                        ])

        st.download_button(
            "📥 Download Changes CSV",
            output.getvalue(),
            file_name="raci_feedback.csv",
            mime="text/csv",
        )

        st.download_button(
            "📥 Download Raw Votes (JSON)",
            json.dumps(votes, indent=2),
            file_name="raci_votes.json",
            mime="application/json",
        )
    else:
        st.info("No votes to export yet.")
