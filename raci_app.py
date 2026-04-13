"""
Interactive RACI Voting App — Softlines Roles & Responsibilities
Participants can vote on each cell and see live agreement/disagreement.

Usage:
    pip install streamlit
    streamlit run raci_app.py --server.headless true
"""

import streamlit as st
import json
import os
from datetime import datetime

# ── RACI Data extracted from the spreadsheet ──────────────────

ROLES = ["AVS", "VM", "ISM", "VC", "MVM", "TL", "Partner Teams"]
RACI_OPTIONS = ["", "R", "A", "C", "I", "E", "RA", "RA C", "CE"]

RACI_DATA = [
    {"bucket": "Negotiations", "task": "Sourcing potential Vendors", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "C", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Negotiations", "task": "Pitching AVS", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "C", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Negotiations", "task": "Signing Vendors to AVS", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "C", "TL": "C", "Partner Teams": ""}},
    {"bucket": "AVS Launch", "task": "Creating SIM and approvals", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "I", "TL": "I", "Partner Teams": ""}},
    {"bucket": "AVS Launch", "task": "Delivering Vendor Launch Plan", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Planning", "task": "Building Category JBP", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "C", "TL": "", "Partner Teams": ""}},
    {"bucket": "Planning", "task": "Building Vendor JBP", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Planning", "task": "Building VGP (JBP, input goals, executional plan)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "I", "MVM": "I", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Planning", "task": "Executing VGP (vendor facing delivery)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "R", "MVM": "I", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Negotiations", "task": "Managing AVN workstream", "owner": "VM",
     "current": {"AVS": "I", "VM": "RA", "ISM": "", "VC": "", "MVM": "CE", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Negotiations", "task": "Negotiate trading terms", "owner": "VM",
     "current": {"AVS": "I", "VM": "RA", "ISM": "", "VC": "", "MVM": "CE", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Negotiations", "task": "Negotiate terms of discounted buys", "owner": "VM",
     "current": {"AVS": "R", "VM": "RA", "ISM": "C", "VC": "C", "MVM": "CE", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Negotiations", "task": "Negotiate other spend (Deals, Marketing, Ads)", "owner": "VM",
     "current": {"AVS": "R", "VM": "RA", "ISM": "", "VC": "", "MVM": "CE", "TL": "C", "Partner Teams": "Ads"}},
    {"bucket": "Negotiations", "task": "Program pitches (Vine, Flex, BTR, DF)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "I", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "Category level internal MBR/QBR", "owner": "VM",
     "current": {"AVS": "C", "VM": "RA", "ISM": "", "VC": "", "MVM": "I", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "Vendor level internal QBR", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "C", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "External QBR", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "C", "MVM": "C", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "Internal WBR (Vendor level, ex profit)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "I", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "Internal WBR (Category level)", "owner": "VM",
     "current": {"AVS": "C", "VM": "RA", "ISM": "", "VC": "", "MVM": "I", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "External WBR", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "Deal Reporting", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "Ads Reporting", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": "Ads"}},
    {"bucket": "Business Reporting", "task": "Stock Reporting (inc indent tracking)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "C", "VC": "", "MVM": "I", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Business Reporting", "task": "Ad hoc reporting", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Advertising", "task": "Sales and reporting", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": "Ads"}},
    {"bucket": "Metric Management", "task": "Deep dive & analyse vendor metrics", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "", "MVM": "", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Metric Management", "task": "Work with vendors to improve metrics", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Metric Management", "task": "Proactively audit vendor metrics, WTS", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Metric Management", "task": "Audit category metrics", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "C", "MVM": "I", "TL": "", "Partner Teams": ""}},
    {"bucket": "BAU", "task": "Weekly calls (WIPs)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "BAU", "task": "Train and upskill vendors on VC", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "R", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "BAU", "task": "Dispute management (PPVs/PQVs)", "owner": "VM",
     "current": {"AVS": "C", "VM": "RA", "ISM": "", "VC": "", "MVM": "E", "TL": "", "Partner Teams": "FinOps"}},
    {"bucket": "ContraCOGS", "task": "Create and send CCOGS - deal funding", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "C", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "ContraCOGS", "task": "Other - Create and send CCOGS", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Selection", "task": "Secure new selection and negotiate holdouts", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "R", "ISM": "", "VC": "", "MVM": "CE", "TL": "C", "Partner Teams": ""}},
    {"bucket": "Selection", "task": "Build out vendor level ranging", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Selection", "task": "Upload new selection", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "New Product Launch", "task": "Execute NPL", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "I", "Partner Teams": "CMM, Ads"}},
    {"bucket": "New Product Launch", "task": "External Vendor reporting on NPL", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Catalogue Management", "task": "Fix incorrect data", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Catalogue Management", "task": "Resolve suppressions", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Catalogue Management", "task": "Proactively audit master catalogue", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "C", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Catalogue Management", "task": "A+ Content", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Catalogue Management", "task": "Broken Variations and IDQ", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Catalogue Management", "task": "Identify and merge duplicate ASINs", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Catalogue Management", "task": "Customer Returns Analysis", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": "CS"}},
    {"bucket": "Operations/Buying", "task": "Phasing committed stock/range (Indenting)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "C", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Operations/Buying", "task": "Execute LTSB/off-cycle buys", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "C", "VC": "C", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Operations/Buying", "task": "Forecasting and consumption tracking", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "C", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Operations/Buying", "task": "Audit inventory levels", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "C", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Operations/Buying", "task": "Negotiate additional stock", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "CE", "ISM": "C", "VC": "", "MVM": "", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Operations/Buying", "task": "Drive Ops initiative with vendors", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": "ISM/IVX"}},
    {"bucket": "Operations/Buying", "task": "Forecasting audits and manual overrides", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "C", "VC": "", "MVM": "", "TL": "", "Partner Teams": "ISM/IVX"}},
    {"bucket": "Operations/Buying", "task": "Audit availability and sourceability signals", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Operations/Buying", "task": "Buying Troubleshooting (PO/SC issues)", "owner": "VCP",
     "current": {"AVS": "C", "VM": "", "ISM": "", "VC": "RA", "MVM": "", "TL": "", "Partner Teams": "ISM/IVX"}},
    {"bucket": "Pricing", "task": "CPI management", "owner": "VM",
     "current": {"AVS": "C", "VM": "RA", "ISM": "", "VC": "", "MVM": "E", "TL": "", "Partner Teams": ""}},
    {"bucket": "Pricing", "task": "Cost & list updates", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Pricing", "task": "Manage CMT mapping", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "C", "MVM": "", "TL": "", "Partner Teams": "Pricing SME"}},
    {"bucket": "Pricing", "task": "Demand monitor Alerts/Andon", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "R", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Profitability", "task": "Deep dive profitability CTC", "owner": "VM",
     "current": {"AVS": "R", "VM": "RA", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Profitability", "task": "Negotiate MCP, AON", "owner": "VM",
     "current": {"AVS": "", "VM": "RA", "ISM": "", "VC": "", "MVM": "E", "TL": "I", "Partner Teams": ""}},
    {"bucket": "Promotions", "task": "Recommend/source deals", "owner": "VM",
     "current": {"AVS": "RA", "VM": "CE", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Promotions", "task": "Vendor Deal strategy", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Promotions", "task": "PAWS approval/review", "owner": "VM",
     "current": {"AVS": "C", "VM": "RA", "ISM": "", "VC": "A", "MVM": "A", "TL": "", "Partner Teams": ""}},
    {"bucket": "Promotions", "task": "Deal execution", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Promotions", "task": "Plan multivendor activations and deals", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Promotions", "task": "Execute multivendor activations and deals", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": "CMM, Ads"}},
    {"bucket": "Promotions", "task": "Deal Management (Readiness, CX, Suppressions)", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "", "TL": "", "Partner Teams": ""}},
    {"bucket": "Merchandising", "task": "Vendor marketing plan", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "C", "ISM": "", "VC": "", "MVM": "I", "TL": "I", "Partner Teams": "CMM, Ads"}},
    {"bucket": "Merchandising", "task": "Execute Activations, Marketing Events", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "", "MVM": "", "TL": "C", "Partner Teams": "CMM, Ads"}},
    {"bucket": "CX", "task": "CX management", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "", "MVM": "", "TL": "C", "Partner Teams": "CMM"}},
    {"bucket": "CX", "task": "CX deep dives", "owner": "AVS",
     "current": {"AVS": "RA", "VM": "", "ISM": "", "VC": "C", "MVM": "", "TL": "", "Partner Teams": ""}},
]

VOTES_FILE = "raci_votes.json"
CORE_ROLES = ["AVS", "VM", "ISM", "VC", "MVM", "TL"]


def load_votes():
    if os.path.exists(VOTES_FILE):
        with open(VOTES_FILE, "r") as f:
            return json.load(f)
    return {}


def save_votes(votes):
    with open(VOTES_FILE, "w") as f:
        json.dump(votes, f, indent=2)


# ── Streamlit App ─────────────────────────────────────────────

st.set_page_config(page_title="SL RACI Voting", page_icon="📋", layout="wide")

st.title("📋 Softlines RACI — Interactive Feedback")
st.caption("Click any cell to vote on what you think the RACI assignment should be. Current assignments shown as defaults.")

# Participant name
participant = st.text_input("Your name (so we can track who voted):", key="participant_name")

if not participant:
    st.warning("Please enter your name above to start voting.")
    st.stop()

votes = load_votes()

# Tabs for voting vs results
tab_vote, tab_results, tab_export = st.tabs(["🗳️ Vote", "📊 Results", "📥 Export"])

with tab_vote:
    st.markdown("**Vote on each cell.** Leave blank if you agree with the current assignment, or select a different value to suggest a change.")

    # Group by bucket
    buckets = {}
    for i, item in enumerate(RACI_DATA):
        buckets.setdefault(item["bucket"], []).append((i, item))

    for bucket, items in buckets.items():
        with st.expander(f"**{bucket}** ({len(items)} tasks)", expanded=False):
            for idx, item in items:
                st.markdown(f"**{item['task']}** — *Owner: {item['owner']}*")
                cols = st.columns(len(CORE_ROLES))
                for j, role in enumerate(CORE_ROLES):
                    current = item["current"].get(role, "")
                    key = f"vote_{participant}_{idx}_{role}"

                    # Find index of current value in options
                    options = ["(agree)", "R", "A", "C", "I", "E", "RA", "CE", "(blank)"]
                    with cols[j]:
                        vote = st.selectbox(
                            role,
                            options,
                            index=0,
                            key=key,
                            label_visibility="visible",
                            help=f"Current: **{current or '—'}**"
                        )
                        # Show current value as reference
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
        total_changes = sum(
            len(pdata.get("votes", {})) for pdata in votes.values()
        )
        col_m1.metric("Participants", len(votes))
        col_m2.metric("Total Suggested Changes", total_changes)
        col_m3.metric("Tasks in RACI", len(RACI_DATA))

        st.markdown("**Who has voted:**")
        for p, pdata in votes.items():
            n_changes = len(pdata.get("votes", {}))
            ts = pdata.get("timestamp", "")[:16].replace("T", " ")
            st.caption(f"✅ **{p}** — {n_changes} change(s) — submitted {ts}")

        st.divider()

        # ── Heatmap table: rows = tasks, cols = roles, cells = vote counts ──
        st.subheader("Disagreement Heatmap")
        st.caption("Cells highlighted 🔴 have the most suggested changes. Numbers show how many people want a different value.")

        # Build data for table
        import pandas as pd

        table_rows = []
        for idx, item in enumerate(RACI_DATA):
            row = {
                "Bucket": item["bucket"],
                "Task": item["task"],
                "Owner": item["owner"],
            }
            for role in CORE_ROLES:
                cell_key = f"{idx}_{role}"
                current = item["current"].get(role, "") or "—"
                change_count = 0
                suggestions = []
                for p, pdata in votes.items():
                    v = pdata.get("votes", {}).get(cell_key)
                    if v:
                        change_count += 1
                        actual = "—" if v == "(blank)" else v
                        suggestions.append(f"{p}→{actual}")

                if change_count > 0:
                    # Show who suggested what
                    parts = []
                    for p, pdata in votes.items():
                        v = pdata.get("votes", {}).get(cell_key)
                        if v:
                            val = "—" if v == "(blank)" else v
                            parts.append(f"{p}:{val}")
                    row[role] = f"{current} → {', '.join(parts)}"
                else:
                    row[role] = current
            table_rows.append(row)

        df = pd.DataFrame(table_rows)

        # Filter to only rows with changes
        filter_option = st.radio(
            "Show:", ["Only tasks with disagreements", "All tasks"],
            horizontal=True
        )
        if filter_option == "Only tasks with disagreements":
            mask = df[CORE_ROLES].apply(lambda row: row.str.contains("⚡").any(), axis=1)
            df_display = df[mask]
        else:
            df_display = df

        if len(df_display) == 0:
            st.success("Everyone agrees with the current RACI! 🎉")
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
        writer.writerow(["Bucket", "Task", "Owner", "Role", "Current Value", "Voter", "Suggested Value"])

        for idx, item in enumerate(RACI_DATA):
            for role in CORE_ROLES:
                cell_key = f"{idx}_{role}"
                current = item["current"].get(role, "")
                for p, pdata in votes.items():
                    v = pdata.get("votes", {}).get(cell_key)
                    if v:
                        writer.writerow([
                            item["bucket"], item["task"], item["owner"],
                            role, current, p, "" if v == "(blank)" else v
                        ])

        st.download_button(
            "📥 Download Changes CSV",
            output.getvalue(),
            file_name="raci_feedback.csv",
            mime="text/csv",
        )

        # Also offer full current state + votes as JSON
        st.download_button(
            "📥 Download Raw Votes (JSON)",
            json.dumps(votes, indent=2),
            file_name="raci_votes.json",
            mime="application/json",
        )
    else:
        st.info("No votes to export yet.")
