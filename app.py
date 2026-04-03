import streamlit as st
import pandas as pd
from fpdf import FPDF
from io import BytesIO
import tempfile
from PIL import Image

# -------------------------------
# Streamlit UI
# -------------------------------
st.set_page_config(page_title="Payslip Generator")
st.title("Payslip Generator")

uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

company_name = st.text_input("Company Name", "ASTHAJYOTI INFO AND PLACEMENT SERVICES")
company_address = st.text_input("Company Address", "(CALIFONIX SECTOR - 85)")
month = st.text_input("Payslip Month", "February 2026")

logo_file = st.file_uploader("Upload Company Logo", type=["png", "jpg", "jpeg"])

# -------------------------------
# Process Excel
# -------------------------------
if uploaded_file is not None:
    df = pd.read_excel(uploaded_file, dtype={"PAYCODE": str})

    # Clean column names
    df.columns = df.columns.str.strip().str.replace('"','').str.replace('\n',' ').str.upper().str.replace('  ',' ')
    df["PAYCODE"] = df["PAYCODE"].astype(str)

    st.success(f"{len(df)} employees loaded")

    if st.button("Generate Payslips PDF"):

        # -------------------------------
        # FIXED LOGO HANDLING (IMPORTANT)
        # -------------------------------
        logo_path = None

        if logo_file is not None:
            try:
                # Convert image to RGB and save as JPG (FPDF safe)
                image = Image.open(logo_file).convert("RGB")

                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
                image.save(temp_file.name, format="JPEG")

                logo_path = temp_file.name

            except Exception as e:
                st.error(f"Logo error: {e}")

        # -------------------------------
        # Create PDF
        # -------------------------------
        pdf = FPDF()
        pdf.set_auto_page_break(auto=False)

        pdf.add_font("DejaVu", "", "DejaVuSans.ttf", uni=True)
        pdf.add_font("DejaVu", "B", "DejaVuSans.ttf", uni=True)

        # -------------------------------
        # Draw Payslip
        # -------------------------------
        def draw_payslip(pdf, x, y, row):
            pdf.set_xy(x, y)

            # Border
            pdf.rect(x, y, 190, 90)

            # -------------------------------
            # LOGO (WORKING 100%)
            # -------------------------------
            if logo_path:
                try:
                    pdf.image(logo_path, x + 3, y + 3, w=25)
                except Exception as e:
                    print("Logo error:", e)

            pdf.set_xy(x, y + 2)

            # Company Header
            pdf.set_font("DejaVu", "B", 10)
            pdf.cell(190, 5, company_name, 0, 2, "C")

            pdf.set_font("DejaVu", "", 8)
            pdf.cell(190, 4, company_address, 0, 2, "C")

            pdf.set_font("DejaVu", "B", 9)
            pdf.cell(190, 5, f"Payslip - {month}", 0, 2, "C")

            pdf.ln(1)

            # Employee Info
            pdf.set_font("DejaVu", "", 8)

            # Bigger PAYCODE
            pdf.set_font("DejaVu", "B", 9)  # increase size (try 10, 11, or 12)
            pdf.cell(63, 4, f"PAYCODE: {row['PAYCODE']}")
            
            # Switch back to normal
            pdf.set_font("DejaVu", "", 8)
            pdf.cell(63, 4, f"Name: {row['NAME']}", 1)
            pdf.cell(64, 4, f"Father: {row['FATHER NAME']}", 1, ln=1)

            pdf.cell(63, 4, f"Dept: {row['DEPARTMENT']}", 1)
            pdf.cell(63, 4, f"Designation: {row['DESIGNATION']}", 1)
            pdf.cell(64, 4, f"DOB: {row['DOB']}", 1, ln=1)

            pdf.cell(63, 4, f"DOJ: {row['DOJ']}", 1)
            pdf.cell(127, 4, f"Bank: {row['BANK NAME']} | A/C: {row['BANK ACCOUNT']} | IFSC: {row['IFSC']}",1, ln=1)

            #pdf.ln(1)

            # Attendance
            pdf.cell(38, 4, f"PR: {row['PR']}", 1)
            pdf.cell(38, 4, f"WOFF: {row['WOFF']}", 1)
            pdf.cell(38, 4, f"LV: {row['LV']}", 1)
            pdf.cell(38, 4, f"EL: {row['EL']}", 1)
            pdf.cell(38, 4, f"PayDays: {row['PAYDAYS']}", 1, ln=1)

            #pdf.ln(1)

            # Salary
            basic = row['BASIC']
            hra = row['HRA']
            gwr = row['GWR_ALW']
            deduction = row['TOTAL DEDUCTION']
            net = row['NET PAY']


            pdf.set_font("DejaVu", "B", 8)
            pdf.cell(95, 5, "Earnings", 1)
            pdf.cell(95, 5, "Deductions", 1, ln=1)

            pdf.set_font("DejaVu", "", 8)
            pdf.cell(95, 5, f"Basic: ₹{basic}", 1)
            pdf.cell(95, 5, f"Total Deduction: ₹{deduction}", 1, ln=1)

            pdf.cell(95, 5, f"HRA: ₹{hra}", 1)
            pdf.cell(95, 5, "", 1, ln=1)

            pdf.cell(95, 5, f"GWR ALW: ₹{gwr}", 1)
            pdf.cell(95, 5, "", 1, ln=1)

            # pdf.set_font("DejaVu", "B", 8)
            # pdf.cell(95, 5, "", 1)
            # pdf.cell(95, 5, "", 1, ln=1)

            pdf.ln(5)

            # Net Pay
            pdf.set_font("DejaVu", "B", 10)
            pdf.cell(190, 6, f"Net Pay: ₹{net}", 0, 1, "C")

            pdf.set_font("DejaVu", "", 6)
            pdf.cell(190, 3, "This is a system generated payslip", 0, 1, "C")

        # -------------------------------
        # Layout (3 per page)
        # -------------------------------
        positions = [(10, 10), (10, 105), (10, 200)]

        count = 0
        for _, row in df.iterrows():
            if count % 3 == 0:
                pdf.add_page()

            x, y = positions[count % 3]
            draw_payslip(pdf, x, y, row)
            count += 1

        # -------------------------------
        # Export PDF
        # -------------------------------
        pdf_data = pdf.output(dest='S').encode('latin1')
        pdf_bytes = BytesIO(pdf_data)

        st.download_button(
            "Download Payslips PDF",
            data=pdf_bytes,
            file_name="Payslips.pdf",
            mime="application/pdf"
        )

        st.success("✅ Payslips generated successfully!")