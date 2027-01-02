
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

    st.write(
        f"**Inspection ID:** `{result.get('inspection_id', 'N/A')}`"
    )

    status = result.get("status", "unknown")

    if result.get("success"):

        st.success(f"Inspection status: {status}")

    else:

        st.error(f"Inspection status: {status}")

        if result.get("error"):
            st.error(result["error"])

    # Vision analysis
    vision_analysis = result.get("vision_analysis")

    if vision_analysis:

        with st.expander(
            "Visual Inspection Analysis",
            expanded=True
        ):
            st.json(vision_analysis)

    # Maintenance work order
    work_order = result.get("maintenance_work_order")

    if work_order:

        st.header("3. Maintenance Work Order")

        priority = work_order.get("priority", "Not specified")

        st.metric(
            "Maintenance Priority",
            str(priority).upper()
        )

        st.markdown("**Assessment Summary**")

        st.write(
            work_order.get(
                "assessment_summary",
                "No assessment summary available."
            )
        )

        st.markdown("**Evidence Reconciliation**")
        st.json(work_order.get("evidence_reconciliation", {}))

        st.markdown("**Potential Maintenance Issues**")
        st.json(work_order.get("potential_maintenance_issues", []))

        st.markdown("**Recommended Actions**")
        st.json(work_order.get("recommended_actions", []))

        st.markdown("**Required Verification**")
        st.json(work_order.get("required_verification", []))

        st.markdown("**Safety Precautions**")
        st.json(work_order.get("safety_precautions", []))

        st.markdown("**Unresolved Questions**")
        st.json(work_order.get("unresolved_questions", []))

    # Generated illustration
    illustration = result.get("generated_illustration")

    if illustration:

        st.header("4. AI-Generated Reference Illustration")

        if illustration.get("success"):

            st.info(
                "This is an AI-generated reference illustration, "
                "not actual inspection evidence."
            )

            st.write(
                illustration.get("description", "")
            )

            st.caption(
                f"Model: {illustration.get('model', 'Not specified')}"
            )

            st.caption(
                f"Generated image location: "
                f"{illustration.get('image_path', 'Not available')}"
            )

            illustration_url = (
                f"{API_BASE_URL}/api/v1/inspections/"
                f"{result['inspection_id']}/illustration"
            )

            st.image(
                illustration_url,
                caption="AI-generated maintenance reference illustration",
                width=600
            )

            st.warning(
                "This is an AI-generated reference illustration, "
                "not actual inspection evidence."
            )

        else:

            st.warning(
                "The maintenance illustration could not be generated. "
                "The inspection and work order may still be available."
            )

            st.caption(
                illustration.get("error", "Unknown illustration error.")
            )

    # Human review
    st.divider()

    if result.get("human_review_required", True):

        st.warning(
            "Human review required: AI-generated findings and "
            "maintenance recommendations must be verified by "
            "qualified personnel before any maintenance action."
        )
