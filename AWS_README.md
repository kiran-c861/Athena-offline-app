# ATHENA — AWS S3 Deployment Guide

Complete step-by-step guide to host the ATHENA website on AWS S3 and serve the `.exe` securely.

---

## 📁 Final Folder Structure

```
athena-static-app/
├── index.html              ← Main landing page
├── css/
│   └── styles.css          ← All styles
├── js/
│   └── app.js              ← Firebase Auth + Razorpay logic
├── assets/                 ← (optional) images / icons
├── release/
│   └── ATHENA.exe          ← Place your built .exe here
├── deploy.py               ← Boto3 auto-deploy script
└── AWS_README.md           ← This file
```

---

## ☁️ AWS S3 Setup (Manual — Console)

### Step 1 — Create an S3 Bucket

1. Go to [AWS S3 Console](https://s3.console.aws.amazon.com/s3/)
2. Click **"Create bucket"**
3. Settings:
   - **Bucket name**: `athena-voice-assistant` *(must be globally unique)*
   - **Region**: `ap-south-1` (Mumbai) recommended for India
   - **Object Ownership**: ACLs disabled (Bucket owner enforced)
   - ❌ Uncheck **"Block all public access"** → confirm the warning
4. Click **Create bucket**

---

### Step 2 — Enable Static Website Hosting

1. Open your bucket → **Properties** tab
2. Scroll to **Static website hosting** → click **Edit**
3. Enable it:
   - **Hosting type**: Host a static website
   - **Index document**: `index.html`
   - **Error document**: `index.html`
4. Click **Save changes**
5. Copy the **Bucket website endpoint** URL — this is your site URL

---

### Step 3 — Set Bucket Policy (Public Read)

1. Go to **Permissions** tab → **Bucket policy** → **Edit**
2. Paste this policy (replace `athena-voice-assistant` with your bucket name):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::athena-voice-assistant/*"
    }
  ]
}
```

3. Click **Save changes**

---

### Step 4 — Upload Website Files

**Option A — AWS Console (manual):**
1. Go to your bucket → **Objects** tab → **Upload**
2. Upload: `index.html`, `css/`, `js/`, `assets/`
3. For `ATHENA.exe`, create a folder called `release/` and upload inside it

**Option B — AWS CLI:**
```bash
# Install AWS CLI first: https://aws.amazon.com/cli/
aws configure   # enter Access Key, Secret Key, Region

# Sync entire site folder to S3
aws s3 sync . s3://athena-voice-assistant --exclude ".git/*" --exclude "deploy.py" --exclude "release/*"

# Upload exe separately
aws s3 cp release/ATHENA.exe s3://athena-voice-assistant/release/ATHENA.exe
```

**Option C — Python deploy script (recommended):**
```bash
pip install boto3
python deploy.py
```

---

## 🔐 Storing ATHENA.exe Securely

The `.exe` is uploaded to `s3://your-bucket/release/ATHENA.exe`.

Since the bucket policy allows public `GetObject`, anyone with the URL can download it.

**To restrict the `.exe` to paid users only**, use one of these approaches:

### Option 1 — JS Validation (current approach)
- The download link is only rendered in the DOM **after** Razorpay's payment callback fires
- Without paying, there is no visible or accessible link
- ✅ Simple, works for most use cases

### Option 2 — Pre-signed URLs via AWS Lambda (advanced, most secure)
1. Make the `release/` folder **private** (remove from public policy)
2. Create an AWS Lambda (Python/Node) that:
   - Verifies the Razorpay `payment_id` with the Razorpay API
   - On success, generates a pre-signed S3 URL valid for 15 minutes
   - Returns the URL to the frontend
3. Call the Lambda from your Razorpay success callback
4. Use the returned URL as the download link

---

## 🔑 Firebase Setup (Google Auth)

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project (e.g. `athena-app`)
3. Go to **Authentication** → **Sign-in method** → Enable **Google**
4. Go to **Project Settings** → **Your Apps** → Add a **Web App**
5. Copy the config object and paste it into `js/app.js`:

```javascript
const firebaseConfig = {
    apiKey: "AIzaSy...",
    authDomain: "athena-app.firebaseapp.com",
    projectId: "athena-app",
    storageBucket: "athena-app.appspot.com",
    messagingSenderId: "123456789",
    appId: "1:123456789:web:abcdef"
};
```

6. In Firebase → **Authentication** → **Settings** → **Authorized domains**
   Add your S3 website domain, e.g.:
   `athena-voice-assistant.s3-website.ap-south-1.amazonaws.com`

---

## 💳 Razorpay — Test vs Live Mode

| Mode | Key ID | Notes |
|------|--------|-------|
| Test | `rzp_test_SMfrxJ6Y6HiEQK` | Already configured in `app.js` |
| Live | `rzp_live_XXXXXXXXX` | Get from Razorpay Dashboard after KYC |

To switch to Live:
1. Go to [Razorpay Dashboard](https://dashboard.razorpay.com/)
2. Complete KYC
3. Replace `RAZORPAY_KEY` in `js/app.js` with your Live Key ID

> ⚠️ **Never put your Razorpay Secret Key in the frontend JS.** Only the Key ID is safe to expose.

---

## 🌐 After Deployment — Update app.js

After running `deploy.py`, copy your `.exe` S3 URL and update `js/app.js`:

```javascript
// Line ~15 in js/app.js
const ATHENA_DOWNLOAD_URL = "https://athena-voice-assistant.s3.ap-south-1.amazonaws.com/release/ATHENA.exe";
```

Then re-deploy:
```bash
python deploy.py
```

---

## 🧪 Local Testing

Serve locally to test Firebase Auth (Google Auth needs HTTPS or localhost):

```bash
# Python built-in server
python -m http.server 8080

# Then open: http://localhost:8080
```

> ⚠️ Google Sign-In only works on `localhost` or domains added to Firebase's Authorized Domains list.

---

## ✅ Deployment Checklist

- [ ] Created S3 bucket with static website hosting enabled
- [ ] Set bucket policy for public read
- [ ] Created Firebase project and enabled Google Auth
- [ ] Pasted Firebase config into `js/app.js`
- [ ] Added S3 website domain to Firebase Authorized Domains
- [ ] Placed `ATHENA.exe` in the `release/` folder
- [ ] Ran `python deploy.py` successfully
- [ ] Updated `ATHENA_DOWNLOAD_URL` in `js/app.js` with final S3 URL
- [ ] Tested Google Sign-In flow
- [ ] Tested Razorpay ₹1 payment in Test Mode
- [ ] Confirmed download link appears after payment

---

## 📞 Your S3 Website URL

After deployment, your site will be live at:

```
http://athena-voice-assistant.s3-website.ap-south-1.amazonaws.com
```

*(replace `athena-voice-assistant` with your actual bucket name)*
