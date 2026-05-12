---
name: nano-banana
description: Use when the user wants to generate an image with Nano Banana, Gemini Nano Banana Pro, Gemini image generation, or asks to "create an image", "generate an image", "make a cover/banner/poster/social asset", or mentions "nano banana skill". General-purpose image generator at any aspect ratio (square, portrait, landscape, widescreen, vertical, ultrawide) for social media covers, ads, banners, posts, stories, marketing assets, illustrations, and product visuals. Optional headshot/reference image support.
---

# Nano Banana - General Image Generation

General-purpose image generation skill using Google's Gemini 3 Pro Image Preview (Nano Banana Pro). Produces any image at any aspect ratio - social covers, ad creatives, thumbnails, banners, posters, hero images, product visuals, illustrations.

Use this skill whenever the user asks to "generate an image", "create a cover/banner/poster", "make a thumbnail", or invokes "nano banana".

---

## First-run onboarding

Before generating the first image in a fresh install, check whether the user has finished setup:

1. **Check for API key** - is `GEMINI_API_KEY` set in `~/.claude/skills/nano-banana/.env`?
   - If not, ask the user for one (free at https://aistudio.google.com/apikey) and write it to the .env file: `GEMINI_API_KEY=<value>`.
2. **Check for venv** - does `~/.claude/skills/nano-banana/.venv/bin/python` exist?
   - If not, instruct the user to rerun `./install.sh nano-banana` from the cloned repo.
3. **Check for a brand profile** - does `~/.claude/skills/nano-banana/config.json` exist?
   - If not, run the onboarding interview (see below) and write the result there.
4. **Check for a headshot** - is `~/.claude/skills/nano-banana/assets/headshots/` non-empty?
   - Not required, but if the user mentions putting themselves in an image and no headshot is on file, ask them to drop one into that folder (or provide a path) and copy it there for future use.

After the first successful run, skip this section unless the user asks to re-onboard.

### Onboarding interview (run once)

If `~/.claude/skills/nano-banana/config.json` does not exist, walk the user through these questions and save their answers:

1. **Brand / project name** - what should images be themed around by default?
2. **Default platform** - YouTube thumbnails? LinkedIn banners? Instagram posts? Ad creatives? Mixed?
3. **Default aspect ratio** - if they didn't pick a single platform, what ratio do they generate most often (`16:9`, `1:1`, `9:16`, `21:9`)?
4. **Primary brand color** - hex code or a description ("electric blue", "off-white + black")
5. **Tone keywords** - 3-5 words describing the brand feel ("premium, dark, cinematic" or "playful, bright, friendly")
6. **Avoid list** - anything they never want in images (e.g. "no stock-photo feel, no glow effects, no emoji")
7. **Headshot?** - do they want their face used by default? If yes, ask for a clean front-facing photo and copy it to `~/.claude/skills/nano-banana/assets/headshots/me.png`.

Save as `~/.claude/skills/nano-banana/config.json`:

```json
{
  "brand_name": "...",
  "default_platform": "...",
  "default_aspect_ratio": "16:9",
  "primary_color": "#0A84FF",
  "tone": ["premium", "dark", "cinematic"],
  "avoid": ["stock-photo feel", "glow effects"],
  "default_headshot": "~/.claude/skills/nano-banana/assets/headshots/me.png"
}
```

At the start of each future generation, read this config and fold the defaults into the prompt unless the user overrides them.

---

## What this skill is for

- Social: Facebook covers, LinkedIn banners, Instagram posts/stories/reels, X headers, TikTok covers
- Ads: paid social creatives, ad sets at multiple ratios, Meta/Google ad assets
- Marketing: blog hero images, email headers, podcast covers, product mockups
- Video: YouTube thumbnails, channel banners, Shorts covers, vertical thumbnails
- Design: splash screens, deck assets, illustrations, logo background concepts
- Any image with a headshot OR no person at all, at any aspect ratio Nano Banana supports

---

## Aspect ratio handling

### Native ratios supported by Nano Banana Pro
The Gemini 3 Pro Image Preview model supports these ratios natively:
- `1:1` - square
- `2:3` - portrait
- `3:2` - landscape (slight)
- `3:4` - portrait
- `4:3` - landscape
- `4:5` - portrait (Instagram feed-friendly)
- `5:4` - landscape (slight)
- `9:16` - vertical (story/short)
- `16:9` - widescreen (default for video thumbnails)
- `21:9` - ultrawide (closest to most banners)

### Semantic aliases (resolve these to a native ratio)
When the user says a word like "square" or "story", map it before calling the script:

| User says | Use ratio |
|-----------|-----------|
| square, post | `1:1` |
| portrait, vertical post | `4:5` |
| landscape | `4:3` |
| widescreen, youtube, video | `16:9` |
| story, reel, short, tiktok, vertical | `9:16` |
| ultrawide, banner, hero | `21:9` |

### Common social media targets (ratio + post-crop)
For platforms whose target ratio isn't native, generate at the closest native ratio with content centered, then crop. The `--crop-to` flag handles this automatically.

| Target | Native generate | Final crop (W x H) |
|--------|-----------------|---------------------|
| Facebook cover | `21:9` | 1640x624 |
| Facebook post / link preview | `1.91:1` -> `21:9` | 1200x630 |
| LinkedIn cover (personal) | `4:1` -> `21:9` | 1584x396 |
| LinkedIn company banner | `4:1` -> `21:9` | 1128x191 |
| LinkedIn post (square) | `1:1` | 1200x1200 |
| Instagram square | `1:1` | 1080x1080 |
| Instagram portrait | `4:5` | 1080x1350 |
| Instagram story / Reel cover | `9:16` | 1080x1920 |
| X (Twitter) header | `3:1` -> `21:9` | 1500x500 |
| X (Twitter) post image | `16:9` | 1600x900 |
| YouTube thumbnail | `16:9` | 1280x720 |
| YouTube channel banner | `16:9` then center-crop | 2560x1440 (safe area 1546x423) |

If the user mentions one of these by name, use the corresponding generate ratio + crop dimensions.

---

## Process

### Step 1: Understand the brief

Get from the user:
- **What** - subject, headline, mood, purpose of the image
- **Where** - what platform / aspect ratio / final dimensions
- **Who** - should a face appear? Whose? (use a headshot from `~/.claude/skills/nano-banana/assets/headshots/` or one the user provides)
- **References** - any logos, screenshots, products, or example images to base style on

If the user already gave you all of this in the prompt, don't re-ask. Just generate.

### Step 2: Pick the aspect ratio

1. If the user gave an exact ratio, use it.
2. If the user named a platform (Facebook cover, IG story, etc.), use the table above.
3. If the user used a semantic word (square, story, banner), map via the aliases table.
4. If no signal, fall back to `default_aspect_ratio` from `config.json`, then to `1:1`.

### Step 3: Gather reference images (only if needed)

If the prompt names a specific logo, product, screenshot, or person whose likeness must match exactly, fetch those references first.

```bash
mkdir -p workspace/refs && \
curl -sL "<url>" -o "workspace/refs/<name>.png" && \
file workspace/refs/<name>.png
```

`file` must report `PNG image data` / `JPEG image data` / etc. - if it reports `HTML document text`, the download was blocked. Try a different source (Wikipedia, GitHub raw, official press kit). Skip references entirely if no real assets are needed.

### Step 4: Generate

Run the generation script using the skill's bundled venv. Headshot is **optional** - only pass `--headshot` if a person should appear in the image.

```bash
~/.claude/skills/nano-banana/.venv/bin/python \
  ~/.claude/skills/nano-banana/scripts/generate_image.py \
  --prompt "<full prompt>" \
  --aspect-ratio "21:9" \
  --output "workspace/<today>/images/<slug>/v1.png"
```

With a headshot:
```bash
~/.claude/skills/nano-banana/.venv/bin/python \
  ~/.claude/skills/nano-banana/scripts/generate_image.py \
  --headshot "/path/to/face.png" \
  --prompt "<full prompt>" \
  --aspect-ratio "16:9" \
  --output "workspace/<today>/images/<slug>/v1.png"
```

With reference images and crop-to:
```bash
~/.claude/skills/nano-banana/.venv/bin/python \
  ~/.claude/skills/nano-banana/scripts/generate_image.py \
  --reference "workspace/refs/logo.png" \
  --prompt "<full prompt>" \
  --aspect-ratio "21:9" \
  --crop-to "1640x624" \
  --output "workspace/<today>/images/<slug>/facebook-cover.png"
```

For multiple concept variations, run the script in parallel (separate Bash calls in one message).

### Step 5: Show and iterate

Show the user the output. If they want changes, pass the previous image as `--reference` and write an edit prompt:

```bash
~/.claude/skills/nano-banana/.venv/bin/python \
  ~/.claude/skills/nano-banana/scripts/generate_image.py \
  --reference "workspace/<today>/images/<slug>/v1.png" \
  --prompt "Edit this image. Keep the overall composition. Change: <what to change>." \
  --aspect-ratio "21:9" \
  --output "workspace/<today>/images/<slug>/v2.png"
```

---

## Script flags reference

| Flag | Required | Purpose |
|------|----------|---------|
| `--prompt` | Yes | The full image prompt |
| `--output` | Yes | Where to save the PNG |
| `--aspect-ratio` | No (default `1:1`) | One of: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 |
| `--headshot` | No | Path(s) to headshot/face reference image(s). Omit for no-person designs |
| `--reference` | No | Path(s) to additional reference images (logos, prior versions, etc.) |
| `--examples` | No | Path(s) to style example images |
| `--crop-to` | No | Final crop in `WxH` format (e.g., `1640x624`). Center-crops after generation |

---

## Prompt patterns

### Typography-only social cover / banner
```
A clean, premium <brand> social media cover in <aspect> aspect ratio.

BACKGROUND: A darkened cinematic <scene>, not a flat solid color. <Color tone> overall, with real environmental texture, depth, and subtle gradient. No glow effects.

HEADLINE (centered or left-aligned): "<Headline>" in bold, heavy, modern sans-serif. White. Large enough to dominate the composition. Letter-spaced tight.

SUBHEAD: "<Subhead>" in medium weight, white at 70% opacity, smaller, directly under the headline.

ACCENT: A single <accent color> element - either a thin underline beneath one word, a small CTA pill that says "<CTA>", or a vertical line at the left edge.

NO PEOPLE. No clutter. No emoji. No stock-photo feel. Premium SaaS / boutique consultancy energy.
```

### Person + headline
```
A <aspect> ratio image. ATTACHED IMAGE 1 is a reference photo of <person> - use their exact likeness.

PERSON: Place them on the <left|right> side of the frame, taking ~<%> of the width, <waist-up|shoulders-up>, with <emotion> expression and dramatic natural lighting.

BACKGROUND: <darkened scene>, cinematic, real-world texture (not a void), <color tone>.

HEADLINE: "<Headline>" placed <position>, bold heavy sans-serif, white, dominating the empty side.

VISUAL ELEMENTS: <list any logos, dashboards, props, with positions>.

STYLE: high contrast, polished, modern, no glow.
```

### Abstract / illustrated visual
```
A <aspect> ratio image. <Subject described visually>. <Color palette>. <Composition style>. <Mood>. <Specific details>.

NO TEXT in the image (or specify exact text if wanted).
```

---

## Quality checklist

- [ ] Aspect ratio matches what the user asked for (or what the platform requires)
- [ ] If `--crop-to` was used, final dimensions are exactly the platform spec
- [ ] If a person was requested, their likeness matches the headshot
- [ ] Background is not a flat solid black void - has real depth/texture
- [ ] Text (if any) is readable at the smallest expected display size
- [ ] No important elements buried in corners that get clipped or covered (e.g., Facebook profile pic overlap on the bottom-left of the cover)
- [ ] High contrast between foreground and background
- [ ] No glow effects, no AI-typical clutter, no emoji unless the user asked

---

## Output convention

```
workspace/<YYYY-MM-DD>/images/<slug>/
  v1.png
  v2.png
  v3.png
  facebook-cover.png   # final cropped output
  refs/                # reference images used
```

The script auto-creates parent directories.

---

## Setup notes

- **API key**: `GEMINI_API_KEY` is read from `~/.claude/skills/nano-banana/.env` (preferred), the current working directory's `.env`, or the process environment - in that order. Get a free key at https://aistudio.google.com/apikey.
- **Dependencies**: `google-genai`, `pillow`. Installed by `install.sh` into `~/.claude/skills/nano-banana/.venv/`. Always invoke the script with that venv's python.
- **Model**: `gemini-3-pro-image-preview` (Nano Banana Pro). Hardcoded in the script.
- **Headshots**: drop user-supplied face references into `~/.claude/skills/nano-banana/assets/headshots/`. The onboarding flow places `me.png` there.
- **Brand defaults**: `~/.claude/skills/nano-banana/config.json` holds the user's brand profile. Read it at the start of each generation.
