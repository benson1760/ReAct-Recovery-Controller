"""
Presentation-only Streamlit demo for the ReAct Recovery Controller.

Live components:
    Claim
    -> EvidenceRetriever
    -> Local evidence corpus
    -> Ranked semantic evidence
    -> RecoveryController decision

Historical component:
    Documented keyword-overlap pages from an earlier project run

Saved experimental components:
    Standard ReAct
    Detection Only
    Enforced Reformulation

Run from the repository root:

    streamlit run ./demo/streamlit_demo.py
"""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st


# =========================================================
# Repository paths
# =========================================================

REPO_ROOT = Path(__file__).resolve().parents[1]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from src.controller.recovery_controller import RecoveryController
from src.retrieval.evidence_retriever import EvidenceRetriever


PILOT_FILE = (
    REPO_ROOT
    / "data"
    / "samples"
    / "fever_pilot_30.json"
)

STANDARD_RESULTS_FILE = (
    REPO_ROOT
    / "results"
    / "metrics"
    / "standard_react_results.json"
)

DETECTION_RESULTS_FILE = (
    REPO_ROOT
    / "results"
    / "metrics"
    / "detection_only_results.json"
)

REFORMULATION_RESULTS_FILE = (
    REPO_ROOT
    / "results"
    / "metrics"
    / "enforced_reformulation_results.json"
)


# =========================================================
# Project constants
# =========================================================

CONTROLLER_THRESHOLD = 0.30

EXPERIMENT_SUMMARY = {
    "standard_react": {
        "cases": 30,
        "correct": 19,
        "accuracy": 0.6333,
    },
    "detection_only": {
        "cases": 30,
        "correct": 21,
        "accuracy": 0.7000,
    },
    "enforced_reformulation": {
        "cases": 30,
        "correct": 16,
        "accuracy": 0.5333,
    },
}


# =========================================================
# Streamlit configuration
# =========================================================

st.set_page_config(
    page_title="ReAct Recovery Controller Demo",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================================================
# Styling
# =========================================================

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }

        .demo-header {
            padding: 1.2rem 1.4rem;
            border-radius: 14px;
            background: linear-gradient(
                120deg,
                #072536 0%,
                #0b4253 55%,
                #087f7a 100%
            );
            color: white;
            margin-bottom: 1rem;
        }

        .demo-header h1 {
            margin: 0;
            font-size: 2.2rem;
        }

        .demo-header p {
            color: #d7eff0;
            font-size: 1.05rem;
            margin-top: 0.4rem;
            margin-bottom: 0;
        }

        .finding-box {
            padding: 1rem 1.1rem;
            border-left: 5px solid #16c4b8;
            border-radius: 8px;
            background-color: #102d39;
            margin-top: 1rem;
            margin-bottom: 1rem;
        }

        .warning-box {
            padding: 1rem 1.1rem;
            border-left: 5px solid #e8a43d;
            border-radius: 8px;
            background-color: #322819;
            margin-top: 1rem;
            margin-bottom: 1rem;
        }

        .historical-box {
            padding: 1rem 1.1rem;
            border-left: 5px solid #dd5d5d;
            border-radius: 8px;
            background-color: #351f23;
            margin-top: 0.6rem;
            margin-bottom: 1rem;
        }

        .controller-box {
            padding: 1rem 1.1rem;
            border-left: 5px solid #4a9eff;
            border-radius: 8px;
            background-color: #10283a;
            margin-top: 1rem;
            margin-bottom: 1rem;
        }

        div[data-testid="stMetric"] {
            border: 1px solid #335866;
            border-radius: 12px;
            padding: 0.7rem;
            background-color: #0b2532;
        }

        div[data-testid="stExpander"] {
            border-color: #345b68;
            border-radius: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# Utility functions
# =========================================================

def load_json(path: Path):
    """Load a JSON file and return None if it does not exist."""

    if not path.exists():
        return None

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def normalize_text(value):
    """Normalize claim text for reliable matching."""

    return " ".join(
        str(value)
        .strip()
        .lower()
        .split()
    )


def find_record(records, claim):
    """Find a saved experimental record matching a claim."""

    if not records:
        return None

    normalized_claim = normalize_text(claim)

    for record in records:
        record_claim = normalize_text(
            record.get("claim", "")
        )

        if record_claim == normalized_claim:
            return record

    return None


def show_condition_card(
    condition_name,
    record,
):
    """Display one saved experimental outcome."""

    st.markdown(
        f"### {condition_name}"
    )

    if record is None:
        st.warning(
            "No saved result is available "
            "for this claim."
        )
        return

    prediction = record.get(
        "prediction",
        "Unavailable",
    )

    correct = bool(
        record.get(
            "correct",
            False,
        )
    )

    st.write(
        f"**Prediction:** `{prediction}`"
    )

    if correct:
        st.success("Correct")
    else:
        st.error("Incorrect")

    controller_action = record.get(
        "controller_action"
    )

    if controller_action:

        if condition_name == "Detection Only":

            low_confidence_detected = (
                controller_action
                == "REFORMULATE"
            )

            st.write(
                "**Low-confidence retrieval detected:** "
                f"`{low_confidence_detected}`"
            )

            if low_confidence_detected:
                st.caption(
                    "Detection Only recorded the trigger "
                    "but did not execute a new retrieval query."
                )

        else:

            st.write(
                "**Controller action:** "
                f"`{controller_action}`"
            )

    reformulated_query = record.get(
        "reformulated_query"
    )

    if (
        reformulated_query
        and condition_name
        == "Enforced Reformulation"
    ):
        st.write(
            "**Reformulated query:**"
        )

        st.code(
            reformulated_query,
            language=None,
        )

    top_page = record.get(
        "top_page"
    )

    if top_page:
        st.caption(
            f"Saved top page: {top_page}"
        )


def show_demo_interpretation(
    selected_name,
    standard_record,
    detection_record,
    reformulation_record,
):
    """Display the prepared interpretation for the selected case."""

    if selected_name.startswith(
        "Primary demo"
    ):
        st.markdown(
            """
            <div class="warning-box">
                <strong>Evidence-depth failure:</strong>
                the final semantic retriever found the
                correct movie page, but the summary did
                not include information about the Oscar
                nomination. Correct page retrieval did not
                guarantee sufficient evidence.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="controller-box">
                <strong>Controller interpretation:</strong>
                the top similarity score is above the
                controller threshold, so the retrieval is
                accepted. The remaining error is caused by
                evidence depth rather than a poor query.
            </div>
            """,
            unsafe_allow_html=True,
        )

    elif selected_name.startswith(
        "Detection improvement"
    ):
        standard_correct = bool(
            standard_record
            and standard_record.get(
                "correct",
                False,
            )
        )

        detection_correct = bool(
            detection_record
            and detection_record.get(
                "correct",
                False,
            )
        )

        if (
            not standard_correct
            and detection_correct
        ):
            st.markdown(
                """
                <div class="finding-box">
                    <strong>Detection corrected the baseline:</strong>
                    the low-confidence warning changed an
                    overconfident <code>REFUTES</code>
                    prediction to the correct
                    <code>NOT ENOUGH INFO</code> label.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
            <div class="controller-box">
                <strong>Controller interpretation:</strong>
                the top retrieval score is below the
                threshold, so the controller identifies
                this as a reformulation candidate.
                Detection Only records the warning without
                executing the new query.
            </div>
            """,
            unsafe_allow_html=True,
        )

    elif selected_name.startswith(
        "Clear successful"
    ):
        st.markdown(
            """
            <div class="finding-box">
                <strong>Clean success case:</strong>
                the retriever found the relevant page,
                the controller accepted the evidence,
                and the model produced the correct FEVER
                label.
            </div>
            """,
            unsafe_allow_html=True,
        )

    if (
        reformulation_record
        and reformulation_record.get(
            "controller_action"
        )
        == "REFORMULATE"
    ):
        st.caption(
            "The Enforced Reformulation condition "
            "generated and used a rewritten query "
            "for this case."
        )


# =========================================================
# Load project data
# =========================================================

pilot_data = load_json(
    PILOT_FILE
) or []

standard_results = load_json(
    STANDARD_RESULTS_FILE
) or []

detection_results = load_json(
    DETECTION_RESULTS_FILE
) or []

reformulation_results = load_json(
    REFORMULATION_RESULTS_FILE
) or []


# =========================================================
# Cache the live project components
# =========================================================

@st.cache_resource(
    show_spinner=(
        "Loading the semantic retriever "
        "and encoding the evidence corpus..."
    )
)
def load_retriever():
    """Load the real project EvidenceRetriever once."""

    return EvidenceRetriever()


@st.cache_resource
def load_controller():
    """Load the real project RecoveryController once."""

    return RecoveryController(
        min_similarity_score=(
            CONTROLLER_THRESHOLD
        )
    )


# =========================================================
# Historical keyword-overlap result
# =========================================================

HISTORICAL_KEYWORD_RESULTS = {
    normalize_text(
        "A River Runs Through It has been "
        "nominated for an Oscar."
    ): [
        {
            "page_title": "Guns N' Roses",
        },
        {
            "page_title": "Melilla",
        },
        {
            "page_title": "Ted Cruz",
        },
    ]
}


# =========================================================
# Prepared demonstration cases
# =========================================================

DEMO_CASES = {
    (
        "Primary demo - retrieval improvement "
        "and evidence-depth limitation"
    ): (
        "A River Runs Through It has been "
        "nominated for an Oscar."
    ),

    (
        "Detection improvement - Hair musical"
    ): (
        "After its revival in 2009 "
        "Hair (musical) won a Tony."
    ),

    (
        "Detection improvement - See.SZA.Run"
    ): (
        "See.SZA.Run is influenced by "
        "Jay-Z and Lil Kim."
    ),

    (
        "Clear successful verification - Libya"
    ): (
        "Libya is a country outside of Africa."
    ),
}


# =========================================================
# Header
# =========================================================

st.markdown(
    """
    <div class="demo-header">
        <h1>ReAct Recovery Controller</h1>
        <p>
            Earlier keyword retrieval versus live semantic
            retrieval, live controller decisions, and saved
            outcomes from three controlled experiments
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info(
    "Live in this demo: semantic retrieval and the "
    "RecoveryController decision. Saved from the completed "
    "experiments: Phi-3 predictions and condition metrics."
)

st.caption(
    "Controller rule: top semantic similarity below "
    "0.3000 triggers REFORMULATE; otherwise the "
    "retrieval is ACCEPTED."
)


# =========================================================
# Demo controls
# =========================================================

selected_name = st.selectbox(
    "Prepared demonstration case",
    options=list(
        DEMO_CASES.keys()
    ),
)

default_claim = DEMO_CASES[
    selected_name
]

claim = st.text_area(
    "FEVER claim",
    value=default_claim,
    height=85,
)

control_col1, control_col2 = (
    st.columns(
        [3, 1]
    )
)

with control_col1:
    run_demo = st.button(
        "Run Live Project Pipeline",
        type="primary",
        use_container_width=True,
    )

with control_col2:
    top_k = st.selectbox(
        "Top results",
        options=[1, 3, 5],
        index=1,
    )


# =========================================================
# Completed experiment summary
# =========================================================

st.markdown("---")

st.subheader(
    "Completed Experiment Summary"
)

metric1, metric2, metric3 = (
    st.columns(3)
)

with metric1:
    st.metric(
        "Standard ReAct",
        "63.33%",
        help=(
            "19 correct out of 30 claims"
        ),
    )

with metric2:
    st.metric(
        "Detection Only",
        "70.00%",
        "+6.67 percentage points",
        help=(
            "21 correct out of 30 claims"
        ),
    )

with metric3:
    st.metric(
        "Enforced Reformulation",
        "53.33%",
        "-10.00 percentage points",
        delta_color="inverse",
        help=(
            "16 correct out of 30 claims"
        ),
    )


# =========================================================
# Execute live retrieval and controller decision
# =========================================================

if run_demo:

    if not claim.strip():
        st.error(
            "Enter a claim before "
            "running the demo."
        )
        st.stop()

    try:
        retriever = load_retriever()

        with st.spinner(
            "Running semantic retrieval "
            "against the local evidence corpus..."
        ):
            retrieved = retriever.search(
                claim,
                top_k=top_k,
            )

        controller = load_controller()

        controller_decision = (
            controller.process(
                claim,
                retrieved,
            )
        )

    except Exception as error:
        st.error(
            "The project pipeline could not run."
        )
        st.exception(error)
        st.stop()

    st.markdown("---")

    st.subheader(
        "1. Retrieval Comparison"
    )

    pilot_record = find_record(
        pilot_data,
        claim,
    )

    info_col1, info_col2 = (
        st.columns(2)
    )

    with info_col1:
        if pilot_record:
            st.write(
                "**FEVER ID:**",
                pilot_record.get(
                    "fever_id"
                ),
            )
        else:
            st.write(
                "**FEVER ID:** Custom claim"
            )

    with info_col2:
        if pilot_record:
            st.write(
                "**Gold label:**",
                pilot_record.get(
                    "gold_label"
                ),
            )
        else:
            st.write(
                "**Gold label:** Unavailable"
            )

    historical_results = (
        HISTORICAL_KEYWORD_RESULTS.get(
            normalize_text(claim)
        )
    )

    if historical_results:

        before_column, after_column = (
            st.columns(2)
        )

        # -------------------------------------------------
        # Earlier pipeline
        # -------------------------------------------------

        with before_column:
            st.markdown(
                "### Earlier Pipeline: "
                "Incomplete Corpus + Keyword Overlap"
            )

            st.caption(
                "Documented pages returned during an "
                "earlier project run. Historical scores "
                "and ranking positions were not recorded."
            )

            for result in historical_results:
                st.error(
                    f"• {result['page_title']}"
                )

            st.markdown(
                """
                <div class="historical-box">
                    <strong>Observed problem:</strong>
                    the earlier pipeline selected
                    unrelated pages, so the model did
                    not receive useful evidence about
                    the film.
                </div>
                """,
                unsafe_allow_html=True,
            )

        # -------------------------------------------------
        # Final pipeline
        # -------------------------------------------------

        with after_column:
            st.markdown(
                "### Final Pipeline: "
                "Complete Corpus + Semantic Retrieval"
            )

            st.caption(
                "Running live against the current "
                "22-page project evidence corpus."
            )

            if retrieved:

                for index, result in enumerate(
                    retrieved,
                    start=1,
                ):
                    page_title = result.get(
                        "page_title",
                        "Unknown page",
                    )

                    score = float(
                        result.get(
                            "score",
                            0.0,
                        )
                    )

                    result_text = (
                        f"{index}. {page_title} "
                        f"- similarity {score:.4f}"
                    )

                    if index == 1:
                        st.success(
                            result_text
                        )
                    else:
                        st.info(
                            result_text
                        )

            else:
                st.warning(
                    "No semantic evidence "
                    "was retrieved."
                )

        st.markdown(
            """
            <div class="finding-box">
                <strong>Final-pipeline improvement:</strong>
                completing the local evidence corpus
                and replacing keyword overlap with
                semantic retrieval moved the correct
                movie page to rank 1.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(
            "The historical result occurred "
            "before the missing movie page was "
            "added to the local corpus. The final "
            "pipeline includes both the completed "
            "22-page corpus and semantic retrieval."
        )

    else:

        st.success(
            "The claim was searched using "
            "the project's actual semantic "
            "EvidenceRetriever."
        )

        st.markdown(
            "### Live Semantic Rankings"
        )

        if retrieved:

            for index, result in enumerate(
                retrieved,
                start=1,
            ):
                page_title = result.get(
                    "page_title",
                    "Unknown page",
                )

                score = float(
                    result.get(
                        "score",
                        0.0,
                    )
                )

                result_text = (
                    f"{index}. {page_title} "
                    f"- similarity {score:.4f}"
                )

                if index == 1:
                    st.success(
                        result_text
                    )
                else:
                    st.info(
                        result_text
                    )

        else:
            st.warning(
                "No semantic evidence "
                "was retrieved."
            )

    # -----------------------------------------------------
    # Live evidence summaries
    # -----------------------------------------------------

    st.markdown(
        "### Live Evidence Summaries"
    )

    if not retrieved:
        st.warning(
            "The retriever returned no evidence."
        )

    for index, result in enumerate(
        retrieved,
        start=1,
    ):
        page_title = result.get(
            "page_title",
            "Unknown page",
        )

        score = float(
            result.get(
                "score",
                0.0,
            )
        )

        summary = result.get(
            "summary",
            "No evidence summary available.",
        )

        with st.expander(
            (
                f"{index}. {page_title} "
                f"- similarity score "
                f"{score:.4f}"
            ),
            expanded=(index == 1),
        ):
            st.write(summary)

    # -----------------------------------------------------
    # Live controller decision
    # -----------------------------------------------------

    st.subheader(
        "2. Live Recovery Controller Decision"
    )

    top_score = (
        float(
            retrieved[0].get(
                "score",
                0.0,
            )
        )
        if retrieved
        else 0.0
    )

    decision_col1, decision_col2, decision_col3 = (
        st.columns(3)
    )

    with decision_col1:
        st.metric(
            "Top Similarity",
            f"{top_score:.4f}",
        )

    with decision_col2:
        st.metric(
            "Controller Threshold",
            f"{CONTROLLER_THRESHOLD:.4f}",
        )

    with decision_col3:
        live_action = (
            controller_decision.get(
                "action",
                "UNKNOWN",
            )
        )

        if live_action == "REFORMULATE":
            st.warning(
                f"Action: {live_action}"
            )
        else:
            st.success(
                f"Action: {live_action}"
            )

    st.write(
        "**Decision reason:**",
        controller_decision.get(
            "reason",
            "Unavailable",
        ),
    )

    live_reformulated_query = (
        controller_decision.get(
            "reformulated_query"
        )
    )

    if live_reformulated_query:

        st.write(
            "**Generated reformulated query:**"
        )

        st.code(
            live_reformulated_query,
            language=None,
        )

        st.caption(
            "The Enforced Reformulation "
            "condition used this type of "
            "rewritten query to perform "
            "another retrieval."
        )

        with st.expander(
            "Optional: show live retrieval "
            "using the reformulated query",
            expanded=False,
        ):
            reformulated_results = (
                retriever.search(
                    live_reformulated_query,
                    top_k=top_k,
                )
            )

            if reformulated_results:

                for index, result in enumerate(
                    reformulated_results,
                    start=1,
                ):
                    reformulated_title = (
                        result.get(
                            "page_title",
                            "Unknown page",
                        )
                    )

                    reformulated_score = float(
                        result.get(
                            "score",
                            0.0,
                        )
                    )

                    st.write(
                        (
                            f"{index}. "
                            f"{reformulated_title} "
                            f"- similarity "
                            f"{reformulated_score:.4f}"
                        )
                    )

            else:
                st.warning(
                    "The reformulated query "
                    "returned no evidence."
                )

    else:
        st.info(
            "The controller accepted the "
            "current retrieval and did not "
            "generate a new query."
        )

    # -----------------------------------------------------
    # Saved experiment outcomes
    # -----------------------------------------------------

    st.subheader(
        "3. Saved Experimental Outcomes"
    )

    st.caption(
        "These outcomes were produced by "
        "the completed 30-claim experiments "
        "using Phi-3 Mini."
    )

    standard_record = find_record(
        standard_results,
        claim,
    )

    detection_record = find_record(
        detection_results,
        claim,
    )

    reformulation_record = find_record(
        reformulation_results,
        claim,
    )

    condition_col1, condition_col2, condition_col3 = (
        st.columns(3)
    )

    with condition_col1:
        show_condition_card(
            "Standard ReAct",
            standard_record,
        )

    with condition_col2:
        show_condition_card(
            "Detection Only",
            detection_record,
        )

    with condition_col3:
        show_condition_card(
            "Enforced Reformulation",
            reformulation_record,
        )

    # -----------------------------------------------------
    # Interpretation
    # -----------------------------------------------------

    st.subheader(
        "4. Interpretation"
    )

    show_demo_interpretation(
        selected_name,
        standard_record,
        detection_record,
        reformulation_record,
    )


# =========================================================
# Failure-analysis summary
# =========================================================

st.markdown("---")

with st.expander(
    "Show baseline failure analysis",
    expanded=False,
):
    failures = pd.DataFrame(
        {
            "Failure Type": [
                "Retrieval Failure",
                "Evidence-Depth Failure",
                "Reasoning Failure",
            ],
            "Count": [
                4,
                4,
                3,
            ],
        }
    )

    failure_col1, failure_col2 = (
        st.columns(
            [1, 1.4]
        )
    )

    with failure_col1:
        st.dataframe(
            failures,
            use_container_width=True,
            hide_index=True,
        )

    with failure_col2:
        st.bar_chart(
            failures.set_index(
                "Failure Type"
            ),
            y="Count",
        )

    st.info(
        "Eight of the eleven baseline "
        "errors were retrieval or "
        "evidence-quality related. "
        "Only three were categorized "
        "as reasoning failures."
    )


# =========================================================
# Footer
# =========================================================

st.markdown("---")

st.caption(
    "Semantic retrieval and the RecoveryController "
    "decision are executed live using the actual "
    "project modules and local corpus. The earlier "
    "keyword-overlap pages are documented from "
    "an earlier project run. Phi-3 outcomes are "
    "loaded from the completed experiment files."
)