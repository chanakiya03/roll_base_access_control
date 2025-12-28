import random
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ==============================
# CONFIG (EDIT THESE)
# ==============================
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

EMAIL_ADDRESS = "chanakiya2003@gmail.com"   # sender Gmail
EMAIL_PASSWORD = "azwz fssx ukox cyjc"      # 16-char Gmail APP PASSWORD (remove spaces)

OTP_EXPIRY_SECONDS = 300  # 5 minutes

# ==============================
# IN-MEMORY OTP STORE
# ==============================
otp_store = {}


# ==============================
# GENERATE OTP
# ==============================
def generate_otp():
    return str(random.randint(100000, 999999))


# ==============================
# SEND EMAIL
# ==============================
def send_email(receiver_email, otp):
    msg = MIMEMultipart()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = receiver_email
    msg["Subject"] = "Email Verification Code"

    body = f"""
Hello,

Your Email Verification OTP is:

{otp}

This OTP is valid for 5 minutes.

If you did not request this, please ignore this email.
"""
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD.replace(" ", ""))
        server.sendmail(EMAIL_ADDRESS, receiver_email, msg.as_string())
        server.quit()
        print("✅ OTP sent successfully.")
    except Exception as e:
        print("❌ Failed to send email:", e)


# ==============================
# REGISTER USER (SEND OTP)
# ==============================
def register_user(email):
    otp = generate_otp()

    otp_store[email] = {
        "otp": otp,
        "created_at": time.time(),
        "verified": False
    }

    send_email(email, otp)


# ==============================
# VERIFY OTP
# ==============================
def verify_otp(email, user_otp):
    if email not in otp_store:
        return "❌ No OTP found. Please register again."

    data = otp_store[email]

    if time.time() - data["created_at"] > OTP_EXPIRY_SECONDS:
        return "❌ OTP expired. Please request a new one."

    if data["otp"] != user_otp:
        return "❌ Invalid OTP."

    data["verified"] = True
    return "✅ Email verified successfully!"


# ==============================
# MAIN
# ==============================
if __name__ == "__main__":
    print("\n=== EMAIL OTP VERIFICATION ===\n")

    user_email = input("Enter email: ").strip()
    register_user(user_email)

    user_otp = input("\nEnter OTP received: ").strip()
    result = verify_otp(user_email, user_otp)

    print("\nResult:", result)




# Client ID
# 13689503524-dhjp9g5ekrver6l33vm4arf2fghb2ne1.apps.googleusercontent.com


# Client secret
# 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
