# AthenaRead

A simple static web project hosted on Amazon S3. This repository includes a lightweight `index.html` site that can be served directly from an S3 bucket configured for static website hosting.

## Project Overview

- **Static website** built with HTML
- **Hosted on Amazon S3** for fast, reliable delivery
- **No server backend required**
- Ideal for demos, landing pages, documentation, or portfolio content

## What’s Included

- `index.html` — the main landing page for the project
- `README.md` — this project summary and deployment guide
- `athena1.png`, `athena2.png`, `athena3.png` — example assets included in the workspace

## Preview Images

Below are sample screenshots and visuals from the project:

![Athena screenshot 1](./athena1.png)

![Athena screenshot 2](./athena2.png)

![Athena screenshot 3](./athena3.png)

## How to Showcase the Project

1. Open `index.html` in a browser to preview the site locally.
2. Customize the page content and images to match your project branding.
3. Highlight the static architecture and fast S3 delivery when presenting.

## Deploying to Amazon S3

Follow these steps to host the project on S3:

1. Sign in to the AWS Management Console.
2. Open the **S3** service.
3. Create a new bucket with a globally unique name.
4. In the bucket settings, enable **Static website hosting**.
   - Choose `Use this bucket to host a website`
   - Set `index.html` as the Index document
5. Upload `index.html` and any asset files (`.png`, `.css`, etc.) to the bucket.
6. Set the bucket policy or object permissions to allow public read access.
7. Use the bucket website endpoint URL to access your hosted site.

## Example Bucket Policy

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::your-bucket-name/*"
    }
  ]
}
```

> Replace `your-bucket-name` with the name of your S3 bucket.

## Optional Enhancements

- Add a custom domain using Amazon Route 53
- Enable HTTPS with Amazon CloudFront
- Add a `404.html` error page
- Use AWS CLI for automated uploads

## Notes

This repository is ideal for a static site presentation and Amazon S3 deployment demo. Customize the content and images in `index.html` to reflect your project story.
