
import os

import requests
import streamlit as st


# --------------------------------------------------
# Configuration
# --------------------------------------------------

API_BASE_URL = os.getenv(
    "APPLICATION_API_URL",
    "http://127.0.0.1:8000"
)

INSPECTION_ENDPOINT = (
    f"{API_BASE_URL}/api/v1/inspections"
)


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Industrial Inspection System",
    page_icon="🏭",
    layout="wide"
)

def render_text_list(items, title_key=None, detail_keys=None):

    if not items:
        st.caption("No information available.")
        return

    if isinstance(items, str):
        st.write(items)
        return

    if not isinstance(items, list):
        st.write(items)
        return

    for index, item in enumerate(items, start=1):

        if isinstance(item, str):
            st.markdown(f"{index}. {item}")
            continue

        if isinstance(item, dict):

            title = (
                item.get(title_key)
                if title_key
                else None
            )

            title = (
                title
                or item.get("description")
                or item.get("observation")
                or item.get("issue")
                or item.get("action")
                or f"Item {index}"
            )

            st.markdown(f"**{index}. {title}**")

            keys = detail_keys or [
                "location",
                "evidence",
                "purpose",
                "uncertainty"
            ]

            for key in keys:

                value = item.get(key)

                if value:
                    label = key.replace("_", " ").title()
                    st.write(f"**{label}:** {value}")

            # Display nested supporting evidence.
            supporting = item.get("supporting_evidence")

            if supporting:
                with st.expander("Supporting evidence"):
                    for evidence in supporting:
                        if isinstance(evidence, dict):
                            st.markdown(
                                f"**{evidence.get('source', 'Evidence')}:** "
                                f"{evidence.get('evidence', '')}"
                            )
                        else:
                            st.write(evidence)

        else:
            st.write(item)


def render_observations(items, title):

    st.markdown(f"**{title}**")

    if not items:
        st.caption("None reported.")
        return

    render_text_list(
        items,
        title_key="observation",
        detail_keys=["location", "evidence"]
    )


# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("🏭 Industrial Visual Inspection")
st.subheader("AI-Assisted Maintenance Work-Order Generator")

st.markdown(
    """
    Upload an industrial component image and describe the
    operator's observations to generate an AI-assisted
    inspection report and maintenance work order.
    """
)

st.divider()


# --------------------------------------------------
# Inspection input
# --------------------------------------------------

st.header("1. Inspection Input")

uploaded_image = st.file_uploader(
    "Upload component image",
    type=["png", "jpg", "jpeg", "webp"],
    help="Maximum supported file size: 15 MB."
)

if uploaded_image is not None:

    st.image(
        uploaded_image,
        caption="Uploaded inspection image",
        width=500
    )

with st.form("inspection_form"):

    complaint = st.text_area(
        "Operator complaint / inspection observation",
        placeholder=(
            "Example: The operator reports possible damage "
            "to the outer cable jacket."
        ),
        height=120
    )

    generate_illustration = st.checkbox(
        "Generate maintenance reference illustration",
        value=True
    )

    submitted = st.form_submit_button(
        "Start AI Inspection",
        type="primary",
        use_container_width=True
    )


# --------------------------------------------------
# Submit inspection
# --------------------------------------------------

if submitted:

    if uploaded_image is None:
        st.error("Please upload a component image.")

    elif not complaint.strip():
        st.error("Please enter an operator complaint or observation.")

    else:

        with st.spinner(
            "Processing inspection. This may take some time..."
        ):

            try:

                image_bytes = uploaded_image.getvalue()

                files = {
                    "image": (
                        uploaded_image.name,
                        image_bytes,
                        uploaded_image.type
                    )
                }

                data = {
                    "complaint": complaint.strip(),
                    "generate_illustration": str(
                        generate_illustration
                    ).lower()
                }

                response = requests.post(
                    INSPECTION_ENDPOINT,
                    files=files,
                    data=data,
                    timeout=300
                )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state["inspection_result"] = result

                    st.session_state["inspection_input_image"] = {
                        "bytes": image_bytes,
                        "name": uploaded_image.name
                    }

                else:

                    try:
                        error_detail = response.json().get(
                            "detail",
                            response.text
                        )
                    except ValueError:
                        error_detail = response.text

                    st.error(
                        f"Inspection request failed "
                        f"({response.status_code}): {error_detail}"
                    )

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to the FastAPI backend. "
                    "Make sure the backend server is running."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The inspection request timed out. "
                    "Check the backend logs before retrying."
                )

            except requests.exceptions.RequestException as error:

                st.error(f"Request error: {error}")

# --------------------------------------------------
# Display inspection results
# --------------------------------------------------

result = st.session_state.get("inspection_result")

if result:

    st.divider()
    st.header("2. Inspection Results")

    st.caption(
        f"Inspection ID: {result.get('inspection_id', 'N/A')}"
    )

    status = result.get("status", "unknown")

    if result.get("success"):
        st.success(f"Inspection completed: {status}")
    else:
        st.error(f"Inspection status: {status}")

        if result.get("error"):
            st.error(result["error"])

    # --------------------------------------------------
    # Visual inspection
    # --------------------------------------------------

    vision = result.get("vision_analysis")

    if vision:

        st.subheader("3. Visual Inspection Analysis")

        st.markdown(
            f"**Component:** "
            f"{vision.get('component_type', 'Not identified')}"
        )

        st.write(
            vision.get(
                "component_description",
                "No component description available."
            )
        )

        col1, col2 = st.columns(2)

        with col1:
            render_observations(
                vision.get("physical_observations", []),
                "Physical Observations"
            )

        with col2:
            render_observations(
                vision.get("physical_abnormalities", []),
                "Detected Abnormalities"
            )

        concerns = vision.get("configuration_concerns", [])

        if concerns:
            st.markdown("**Configuration Concerns**")
            render_text_list(concerns)

        with st.expander("Image quality and inspection limitations"):

            st.write(
                "**Image quality:**",
                vision.get("image_quality", "Not specified")
            )

            st.markdown("**Uncertainty and limitations**")
            render_text_list(
                vision.get("uncertainty_and_limitations", [])
            )

            st.markdown("**Recommended verification**")
            render_text_list(
                vision.get("recommended_verification", [])
            )

    # --------------------------------------------------
    # Maintenance work order
    # --------------------------------------------------

    work_order = result.get("maintenance_work_order")

    if work_order:

        st.divider()
        st.header("4. Maintenance Work Order")

        priority = work_order.get(
            "priority",
            "Not specified"
        )

        priority = (
            priority.value
            if hasattr(priority, "value")
            else str(priority)
        )

        priority = priority.upper()

        st.markdown("**Maintenance Priority**")

        if priority == "CRITICAL":
            st.error(priority)
        elif priority == "HIGH":
            st.warning(priority)
        elif priority == "MEDIUM":
            st.info(priority)
        else:
            st.success(priority)

        st.markdown("**Assessment Summary**")

        st.write(
            work_order.get(
                "assessment_summary",
                "No assessment summary available."
            )
        )

        st.markdown("**Evidence Reconciliation**")

        # This field is a string, not JSON.
        reconciliation = work_order.get(
            "evidence_reconciliation"
        )

        if reconciliation:
            st.write(reconciliation)
        else:
            st.caption("No evidence reconciliation available.")

        st.markdown("**Potential Maintenance Issues**")

        render_text_list(
            work_order.get("potential_maintenance_issues", []),
            title_key="issue",
            detail_keys=["uncertainty"]
        )

        st.markdown("**Recommended Actions**")

        render_text_list(
            work_order.get("recommended_actions", []),
            title_key="action",
            detail_keys=["purpose"]
        )

        col1, col2 = st.columns(2)

        with col1:

            with st.expander("Required Verification"):

                render_text_list(
                    work_order.get("required_verification", [])
                )

            with st.expander("Required Expertise"):

                render_text_list(
                    work_order.get("required_expertise", [])
                )

        with col2:

            with st.expander("Safety Precautions", expanded=True):

                render_text_list(
                    work_order.get("safety_precautions", [])
                )

            with st.expander("Unresolved Questions"):

                render_text_list(
                    work_order.get("unresolved_questions", [])
                )

        with st.expander("Additional Limitations"):

            render_text_list(
                work_order.get("limitations", [])
            )

    # --------------------------------------------------
    # Original image versus generated illustration
    # --------------------------------------------------

    illustration = result.get("generated_illustration")

    if illustration:

        st.divider()
        st.header("5. Maintenance Reference Illustration")

        if illustration.get("success"):

            st.info(
                "The following illustration is AI-generated. "
                "It is not the original inspection image or "
                "verified evidence of the component's condition."
            )

            image_info = st.session_state.get(
                "inspection_input_image"
            )

            original_col, generated_col = st.columns(2)

            with original_col:

                st.markdown("**Original Inspection Image**")

                if image_info:

                    st.image(
                        image_info["bytes"],
                        caption=image_info["name"],
                        use_container_width=True
                    )
                else:
                    st.caption(
                        "Original image is not available in this session."
                    )

            with generated_col:

                st.markdown("**AI-Generated Reference Illustration**")

                illustration_url = (
                    f"{API_BASE_URL}/api/v1/inspections/"
                    f"{result['inspection_id']}/illustration"
                )

                st.image(
                    illustration_url,
                    use_container_width=True
                )

            st.caption(
                f"Generation model: "
                f"{illustration.get('model', 'Not specified')}"
            )

            st.caption(
                illustration.get("description", "")
            )

        else:

            st.warning(
                "The maintenance illustration could not be generated. "
                "The inspection report and work order remain available."
            )

            st.caption(
                illustration.get(
                    "error",
                    "Unknown illustration error."
                )
            )

    # --------------------------------------------------
    # Human review
    # --------------------------------------------------

    st.divider()

    if result.get("human_review_required", True):

        st.warning(
            "Human review required. All AI-generated findings "
            "and maintenance recommendations must be verified "
            "by qualified personnel before maintenance action."
        )