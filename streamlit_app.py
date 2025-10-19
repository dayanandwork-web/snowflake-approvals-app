# ------------------------------
# 📄 Document Approval Streamlit App
# ------------------------------

import streamlit as st
from snowflake.snowpark.context import get_active_session
from datetime import datetime

# ✅ Get active Snowflake session
session = get_active_session()

# ------------------------------
# Streamlit UI
# ------------------------------
st.title("📩 Document Approval Portal")

st.markdown("""
Use this form to approve a document and automatically send an email notification.
""")

# --- Input fields ---
doc_id = st.text_input("Document ID")
approver = st.text_input("Approved By", "Dayanand Mamidyala")
recipient = st.text_input("Recipient Email", "dayanand.work@gmail.com")

# ------------------------------
# Helper: Send Email Function
# ------------------------------
def send_email(recipient: str, subject: str, body_html: str):
    """Send email using Snowflake's notification integration"""
    sql = f"""
        CALL SYSTEM$SEND_EMAIL(
          'DOC_APPROVAL_EMAIL_INT',
          '{recipient}',
          '{subject.replace("'", "''")}',
          '{body_html.replace("'", "''")}',
          'text/html'
        );
    """
    return session.sql(sql).collect()

# ------------------------------
# Button: Approve & Notify
# ------------------------------
if st.button("✅ Approve & Send Notification"):
    if not (doc_id and approver and recipient):
        st.warning("Please fill in all fields before proceeding.")
        st.stop()

    # 1️⃣ Update document status in Snowflake
    update_sql = f"""
        UPDATE MYRESULTS.TGT.DOCUMENT_APPROVALS
        SET STATUS = 'APPROVED',
            APPROVED_BY = '{approver.replace("'", "''")}',
            APPROVED_AT = CURRENT_TIMESTAMP()
        WHERE DOC_ID = {doc_id};
    """
    session.sql(update_sql).collect()

    # 2️⃣ Compose the email body
    subject = f"Document {doc_id} Approved"
    body_html = f"""
    <p>Hello,</p>
    <p>The document <b>{doc_id}</b> has been <b>approved</b> by <b>{approver}</b>.</p>
    <p>Approval Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    <p>Regards,<br><b>Document Approval System</b></p>
    """

    # 3️⃣ Send the email
    try:
        send_email(recipient, subject, body_html)
        st.success(f"✅ Document {doc_id} approved and email sent to {recipient}")
    except Exception as e:
        st.error(f"❌ Failed to send email: {e}")

    # 4️⃣ (Optional) Log the event
    log_sql = f"""
        INSERT INTO MYRESULTS.TGT.EMAIL_LOG (DOC_ID, RECIPIENT, SUBJECT, BODY, SENT_AT)
        VALUES (
            {doc_id},
            '{recipient}',
            '{subject.replace("'", "''")}',
            '{body_html.replace("'", "''")}',
            CURRENT_TIMESTAMP()
        );
    """
    try:
        session.sql(log_sql).collect()
    except Exception:
        pass

