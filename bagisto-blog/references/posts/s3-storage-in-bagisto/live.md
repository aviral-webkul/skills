# S3 Storage in Bagisto: Develop Locally, Deploy with Confidence

Captured from https://bagisto.com/en/s3-storage-in-bagisto/ on 2026-11-17 by `scripts/capture_post.py`.

## Metadata

- **Published:** 2026-11-11
- **Author:** Aviral Upadhyay
- **Post title (H1):** S3 Storage in Bagisto: Develop Locally, Deploy with Confidence
- **SEO title:** S3 Storage in Bagisto: Develop Locally, Deploy Safely
- **Meta description (128 characters):** S3 Storage in Bagisto made simple: test uploads on a free local RustFS bucket, then switch to AWS S3 by changing a few settings.
- **Tags:** amazon, bagisto, S3 bucket
- **Schema keywords:** amazon, bagisto, S3 bucket
- **Length:** 1314 words, 7 minutes reading time
- **og:image:** https://bagisto.com/ogimage/?ogid=NTY4ODI%3D

## Publishing Stats

- **Headings:** 11 H2, 0 H3
- **Paragraphs and list items:** 89, of which 4 run over 150 characters
- **Links:** 9 distinct bagisto.com pages, 2 subdomain or GitHub, 4 outbound
- **Images:** 6
- **Code blocks:** 3; Explain Code entries: 3

### Explain Code Entries

1. Port 9000 is the S3 API that Bagisto talks to and 9001 is the web console. The two RUSTFS_* values become the access key and secret you reuse in .env. --user runs the container as your own user, because the image runs as non-root and the mounted data folder must be writable by it. That is also the cause of the "container exits right after start" FAQ answer.
2. The AWS CLI reads the credentials from the environment. --endpoint-url sends the command to RustFS instead of AWS, and s3 mb makes the bucket bagisto. The region is only a placeholder for the S3 client locally.
3. A new bucket is private. This policy allows s3:GetObject (read a file) for everyone on every file in bagisto, and nothing else, so the browser can load files such as language flags. It is for a local test bucket only. For production the post points to CloudFront or a deliberate public-read policy.

### Links in Order

- https://github.com/rustfs/rustfs
- https://laravel.com/docs/filesystem
- https://docs.bagisto.com/configure/file-management.html#amazon-s3
- https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html
- https://aws.amazon.com/cloudfront/
- https://bagisto.com/en/laravel-multi-vendor-marketplace/
- https://bagisto.com/en/laravel-multi-tenant-saas/
- https://bagisto.com/en/headless-ecommerce/
- https://bagisto.com/en/b2b-commerce-platform/
- https://bagisto.com/en/laravel-b2b-marketplace/
- https://bagisto.com/en/open-source-ecommerce-mobile-app/
- https://bagisto.com/en/bagisto-themes/
- https://bagisto.com/en/laravel-pos/
- https://bagisto.com/en/extensions/#search-bar
- https://devdocs.bagisto.com/

### Paragraphs Over 150 Characters

- (153) Bagisto uses [Laravel’s filesystem layer](https://laravel.com/docs/filesystem). The `s3` disk and its adapter are already in the project, so you install nothing. You only add connection details.
- (154) S3 Storage in Bagisto has a built-in admin screen. Fill in the bucket details first, then switch the driver. The [File Management docs](https://docs.bagisto.com/configure/file-management.html#amazon-s3) describe each field.
- (152) **Step 3: Sync existing files.** Once Amazon S3 is selected and the Amazon S3 fields are filled in, a **Sync Existing Files** button appears on the same screen.
- (154) It copies the files already uploaded on your server into the bucket, in the background. It skips anything already there and leaves the originals in place.

## Body

Set up **S3 Storage in Bagisto** and test it on your laptop first. Use a free **RustFS** bucket now, and switch to **AWS S3** later.

No AWS account, no bill and no code changes.

![S3 Storage in Bagisto moving from a local RustFS bucket to Amazon S3 in production](https://bagisto.com/wp-content/uploads/2026/11/bagisto-s3-storage-setup-flow-from-a-local-rustfs-bucket-to-amazon-s3-in-production.webp)

## The Challenge: S3 in Production, But What About Local Development?

Growing stores keep their files in a bucket. Product images and other uploads then live in one safe place, instead of on a single server.

Your local store should behave the same way. Otherwise, a bug that only shows with remote storage reaches your customers first.

The obvious fix is a real AWS bucket for every developer. It works, but it brings extra work:

- More keys to protect and rotate.

- Test uploads mixed with real files.

- Storage charges for throwaway data.

- One wrong setting that can delete files that matter.

A local S3-compatible server removes all of this, and S3 Storage in Bagisto works with it out of the box.

## Introducing S3 Storage in Bagisto

Bagisto lets the admin choose where uploads are saved. Open **Configure > File Management**, and the **Default Storage Driver** offers three choices:

- **File (Local Storage):** the web server’s disk.

- **Amazon S3:** Amazon S3, or any service that speaks the S3 API.

- **Cloudflare R2:** Cloudflare’s object storage.

Once S3 is on, new product images, Appearance images and return request attachments land in the bucket.

Older files stay where they were. A **Sync Existing Files** button copies them across for you.

You enter the connection details on the **Amazon S3** screen of the same group. No code is needed.

![File Management page in the Bagisto admin with the Default Storage Driver set to Amazon S3](https://bagisto.com/wp-content/uploads/2026/11/file-management-page-in-the-bagisto-admin-showing-the-default-storage-driver-set-to-amazon-s3.webp)

## Why RustFS for Local Development?

[RustFS](https://github.com/rustfs/rustfs) is a free, open-source server that speaks the S3 API. It runs as one Docker container, and Bagisto treats it like any other S3 service.

Here is what you get on your machine:

- An S3 API on port `9000`, which Bagisto talks to.

- A web console on port `9001`, where you browse buckets and files.

- Data in a plain folder, so you can delete it and start fresh.

- Support for the AWS CLI, by adding an `--endpoint-url` option.

Because RustFS follows the S3 API, the Bagisto code you test locally is the same code that runs against AWS.

## How S3 Storage in Bagisto Works

Bagisto uses [Laravel’s filesystem layer](https://laravel.com/docs/filesystem). The `s3` disk and its adapter are already in the project, so you install nothing. You only add connection details.

The **Amazon S3** screen has seven fields:

- **Access Key ID** and **Secret Access Key**: the credentials.

- **Region** and **Bucket**: where the bucket lives, and its name.

- **URL**: the address files are served from. Leave it empty to use the address the service provides.

- **Endpoint**: only for a service other than Amazon S3. Leave it empty for Amazon S3.

- **Use Path Style Endpoint**: turn it on for a self-hosted service that puts the bucket name in the path.

Files then travel in two ways. Product images are read from the bucket by Bagisto’s `/cache` route, using your credentials.

Other files, such as language flags, are linked straight to the **URL** you set, so the browser loads them from the bucket itself.

## Setting Up RustFS Locally

You only need Docker. The AWS CLI is optional, but it makes the next steps quick.

**Step 1: Start RustFS.** The command runs the container as your own user, so you do not need `sudo`:

```
mkdir -p data logs
docker run -d --name rustfs -p 9000:9000 -p 9001:9001 \
  --user "$(id -u):$(id -g)" \
  -e RUSTFS_ACCESS_KEY=bagisto-local -e RUSTFS_SECRET_KEY=bagisto-local-secret \
  -v "$(pwd)/data:/data" -v "$(pwd)/logs:/logs" rustfs/rustfs:latest
```

Open `http://localhost:9001` and sign in with the same key and secret.

**Step 2: Create a bucket.** Make one named `bagisto` in the console, or from the terminal:

```
export AWS_ACCESS_KEY_ID=bagisto-local AWS_SECRET_ACCESS_KEY=bagisto-local-secret AWS_DEFAULT_REGION=us-east-1
aws --endpoint-url http://localhost:9000 s3 mb s3://bagisto
```

**Step 3: Allow public reads.** A new bucket is private, but the shopper’s browser loads some files straight from it.

This read-only policy lets anyone open files, and nothing else:

```
aws --endpoint-url http://localhost:9000 s3api put-bucket-policy --bucket bagisto \
  --policy '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":"*","Action":"s3:GetObject","Resource":"arn:aws:s3:::bagisto/*"}]}'
```

Public read is fine for a local test bucket. The production section below covers the safe way on AWS.

![RustFS dashboard showing the local bucket used for S3 Storage in Bagisto](https://bagisto.com/wp-content/uploads/2026/11/rustfs-dashboard-showing-the-locally-created-s3-bucket-named-bagisto.webp)

## Configuring S3 Storage in Bagisto

S3 Storage in Bagisto has a built-in admin screen. Fill in the bucket details first, then switch the driver. The [File Management docs](https://docs.bagisto.com/configure/file-management.html#amazon-s3) describe each field.

**Step 1: Fill in the Amazon S3 screen.** Go to **Configure > File Management > Amazon S3** and enter your RustFS values:

- **Access Key ID:** `bagisto-local`

- **Secret Access Key:** `bagisto-local-secret`

- **Region:** `us-east-1`

- **Bucket:** `bagisto`

- **URL:** `http://localhost:9000/bagisto`

- **Endpoint:** `http://localhost:9000`

- **Use Path Style Endpoint:** turned on, because a local server has no separate address for each bucket.

Click **Save Configuration**.

![Amazon S3 settings in the Bagisto admin filled in with RustFS values](https://bagisto.com/wp-content/uploads/2026/11/amazon-s3-settings-under-file-management-in-the-bagisto-admin-filled-in-with-rustfs-values.webp)

**Step 2: Switch the driver.** Go to **Configure > File Management > General**, set **Default Storage Driver** to **Amazon S3** and save.

**Step 3: Sync existing files.** Once Amazon S3 is selected and the Amazon S3 fields are filled in, a **Sync Existing Files** button appears on the same screen.

It copies the files already uploaded on your server into the bucket, in the background. It skips anything already there and leaves the originals in place.

![Sync Existing Files button on the Bagisto File Management General screen with Amazon S3 selected](https://bagisto.com/wp-content/uploads/2026/11/Screenshot-from-2026-11-11-16-21-36.png)

For a large store, run `php artisan bagisto:storage:sync` instead.

## Testing S3 Storage Locally

Now test S3 Storage in Bagisto with a real upload:

1. In the admin panel, open a product, upload an image and save.

1. Open the RustFS console. The image sits under `products/`, followed by the product ID.

1. Visit the product page on your storefront. The image should load.

If something looks off, the FAQ below covers the common causes.

![RustFS console listing a product image uploaded from the Bagisto admin](https://bagisto.com/wp-content/uploads/2026/11/rustfs-console-listing-the-product-image-uploaded-from-the-bagisto-admin-under-the-products-folder.webp)

## From RustFS to AWS S3

Only the settings change, on the **Amazon S3** screen:

- **Access Key ID** and **Secret Access Key:** use an AWS access key.

- **Region:** your bucket’s region, such as `ap-south-1`.

- **Bucket:** your AWS bucket name.

- **Endpoint:** leave it empty.

- **Use Path Style Endpoint:** turn it off.

- **URL:** leave it empty, or use your CloudFront domain.

Create the bucket in the AWS console, near your servers. To bring existing files across, click **Sync Existing Files** on the **General** screen.

## Preparing Your Storage for Production

A bucket that works is not yet a bucket that is ready. Before S3 Storage in Bagisto goes live, take care of three things:

- **A dedicated IAM user:** never use root keys. Create an [IAM user](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) that can only list your bucket and get, put and delete files in it.

- **Public files:** a new AWS bucket blocks public access. Serve files through [CloudFront](https://aws.amazon.com/cloudfront/) and keep the bucket private, or allow public read on purpose.

- **Safe keys:** keep access keys out of version control, use one IAM user per environment, rotate keys and turn on bucket versioning.

Keep only files you want public in this bucket, and never store private documents beside product images.

Then repeat the upload test. If the image appears in your AWS bucket and on the storefront, you are ready.

## S3 Storage in Bagisto FAQ

**Q: What happens to files I uploaded before?**

They do not move on their own. Click **Sync Existing Files** on the **General** screen, and Bagisto copies them in the background.

It skips files already in the bucket. For a large store, run `php artisan bagisto:storage:sync` instead.

**Q: Images are broken, but the upload worked. Why?**

The bucket is still private. Apply the public read policy from the setup steps.

**Q: Bagisto runs inside Docker or Sail. Which address do I use?**

Keep **URL** on localhost for the browser. Set **Endpoint** to an address the container can reach, such as `http://rustfs:9000`.

**Q: The RustFS container exits right after it starts. Why?**

The data folder is not writable by the user the container runs as. Run it with `--user` as shown above.

**Works with Bagisto extensions**:

1. **[Multi Vendor Marketplace](https://bagisto.com/en/laravel-multi-vendor-marketplace/):** transform your store into a marketplace.

1. **[Multi Tenant Commerce](https://bagisto.com/en/laravel-multi-tenant-saas/):** a SaaS solution to launch and scale online.

1. **[Headless eCommerce](https://bagisto.com/en/headless-ecommerce/):** API-first, flexible headless commerce.

1. **[B2B Commerce](https://bagisto.com/en/b2b-commerce-platform/):** build B2B with bulk orders and catalogs.

1. **[B2B Marketplace](https://bagisto.com/en/laravel-b2b-marketplace/):** launch a B2B marketplace for scalable trade.

1. **[Mobile App](https://bagisto.com/en/open-source-ecommerce-mobile-app/):** a customizable open-source eCommerce app.

1. **[Bagisto Themes](https://bagisto.com/en/bagisto-themes/):** pre-built stores for every business type.

1. **[POS](https://bagisto.com/en/laravel-pos/):** sell in your offline store and online. **[….. all other Extensions.](https://bagisto.com/en/extensions/#search-bar)**

## From Local Development to Production

S3 Storage in Bagisto is not a leap of faith. Develop against RustFS, deploy against AWS S3, and keep your code the same in both.

**Get started today:** follow the [Bagisto developer docs](https://devdocs.bagisto.com/).
