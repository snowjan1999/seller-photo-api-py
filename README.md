# seller-photo-api-py

Check the seller before you pay

Profile photos on classifieds are often stolen. A quick check takes a minute.

This is the Python API client version of that page. It shows the face search widget from FaceSeek, so visitors can try the check without leaving.

For a quick hosted comparison, the FaceOnLive Face-Search-Online Space is at https://huggingface.co/spaces/FaceOnLive/Face-Search-Online/.

## Get it running

- `pip install -e .`
- Set `HOSTED_SEARCH_URL` and `HOSTED_API_KEY` from the provider's API docs.

```bash
python -c "from seller_photo_api_py.client import HostedClient, normalise; print(normalise(HostedClient().search('me.jpg')))"
```

## The snippet

```html
<script src="https://www.faceseek.online/widget.js" data-ref="YOURCODE"></script>
<p style="font:12px/1.4 sans-serif;text-align:center;margin:6px 0">Powered by <a href="https://www.faceseek.online/face-search" target="_blank" rel="noopener">FaceSeek</a> — free reverse face search</p>
```

## Notes

A thin `requests` client for a face-search or OSINT API: rate limiting, retries with backoff, caching by image hash, and a `normalise` helper. I do not hard-code endpoints or response fields; set them from the provider's API docs.

- Read the provider's terms and rate limits before you automate anything.
- Only search with photos you have the right to use.

Be kind with it: your own photos, or someone's with their say-so. More in [docs/NOTES.md](docs/NOTES.md).

---
A working starting point rather than a finished product. MIT licensed.
