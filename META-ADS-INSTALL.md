# Part 1: What You're Getting (Meta Ads Edition)

This is the same Nano Banana skill at the top of this repo, but pre-configured for **Meta ad creative production** - the static image side of your campaigns.

I walk through using Nano Banana for ad creatives in the Meta Ads + Claude Code video here: https://youtu.be/_TODO_VIDEO_URL_

If you want the general image generation install (thumbnails, banners, social covers), use the install in [README.md](./README.md) instead. The install below sets defaults tuned for ad creatives specifically.

## What's Different In This Install

- **Default aspect ratio: 4:5** (Meta's most universal ratio - works in Feed + Reels + Story crops without losing the headline)
- **Brand profile pre-loaded** from your `/business-context-setup` output (if present) so every ad creative inherits your tone, color, and avoid-list automatically
- **No headshot by default** (ad creatives usually feature ICP-lookalikes, not your face). You can still pass `--headshot` when you want yourself in the ad
- **Wired to consume your `/ad-strategy` output** - hand it the strategy file and it batch-generates every static creative the strategy calls for, in one shot

## What It Does (For Ads)

Your `/ad-strategy` output includes a creative production plan: "7 statics, here are the angles, here are the hooks, here are the formats." Instead of opening Figma 7 times, you point Nano Banana at the strategy and it:

1. Reads each creative concept from the strategy
2. Writes a comprehensive image prompt for each (using your brand profile as the style anchor)
3. Calls Gemini Nano Banana Pro 7 times in parallel
4. Saves 7 PNGs to a folder
5. Opens the folder for your review

Cost: ~5-10 cents per image generation. Generating 50 statics costs ~$5 and takes 10 minutes.

You then approve the winners, request regenerations on the misses, and pipe the approved set into `/meta-ads` to launch.

## What You Need

- **Google AI Studio API key** (free tier covers a generous number of image generations per day) - https://aistudio.google.com/apikey
- **Claude Code** - https://claude.ai/code
- (Recommended) **`/business-context-setup`** installed first - so brand profile is auto-populated
- (Recommended) **`/ad-strategy`** installed first - so you can batch-generate from a strategy file

The skill works without those (just describe the image inline), but it's much faster with them.

## Heads Up

- **Text rendering** in AI images is hit-or-miss. For headlines longer than 5 words, expect 1-2 iterations. Practical tip: keep headlines short, request iterations, accept that 10-15% of generations need regen.
- **Real product photos**: if you're advertising a SPECIFIC product (e.g. a real client's actual sunglasses or supplement bottle), AI generation alone won't match the product. The workflow there is: generate model without product → composite real product in → then animate. This skill handles the model generation; product compositing is a separate manual step. (See the YouTube video at L92-95 of the script for the distinction.)

---

# Part 2: Copy-Paste This Into Claude Code

```
I want you to install the Nano Banana skill from https://github.com/bosar-academy/cc-nano-banana with Meta Ads creative defaults, and walk me through setup.

Step 1 - Install the skill:

Run:
  git clone https://github.com/bosar-academy/cc-nano-banana.git /tmp/cc-nano-banana
  cd /tmp/cc-nano-banana && ./install.sh --all

The installer will:
- Copy the skill to ~/.claude/skills/nano-banana/
- Create a Python venv inside that folder with google-genai + pillow installed

Confirm both happened.

Step 2 - Get my Gemini API key:

Tell me to grab a free key from https://aistudio.google.com/apikey and paste it back to you. Once I give it to you, write it to ~/.claude/skills/nano-banana/.env:

GEMINI_API_KEY=<my key>

Step 3 - Brand profile (Meta Ads defaults):

Walk me through these questions one at a time and write the answers to ~/.claude/skills/nano-banana/config.json:

1. Brand or project name (the offer or business this ad creative is for)
2. Default platform - choose "meta-ads" (auto-sets 4:5 aspect ratio)
3. Default aspect ratio - confirm 4:5 for Meta Ads (or override if I want 1:1 or 9:16 only)
4. Primary brand color (hex code or description)
5. Tone keywords - 3 to 5 words describing the brand feel
6. Avoid list - elements never wanted ("no stock-photo feel, no glow effects, no emoji, no AI hands")

If I've already run /business-context-setup, ask: "I see you have a CLAUDE.md + context files at <path>. Want me to read your brand voice + identity files and populate the brand profile from them instead?" - and if yes, do that.

Save as:
{
  "brand_name": "...",
  "default_platform": "meta-ads",
  "default_aspect_ratio": "4:5",
  "primary_color": "#...",
  "tone": ["...", "...", "..."],
  "avoid": ["...", "..."],
  "default_headshot": null
}

Step 4 - Verify and test:

Confirm the skill is installed at ~/.claude/skills/nano-banana/SKILL.md, the venv exists at ~/.claude/skills/nano-banana/.venv/bin/python, my config.json is written, and my .env has the API key.

Then generate one test ad creative to prove the pipeline works end-to-end:

  Prompt: "A 4:5 ratio premium ad creative. BACKGROUND: a cinematic dark scene with subtle texture. HEADLINE (centered top): 'YOUR HOOK HERE' in bold heavy modern sans-serif, white. SUBHEAD: '<brand_name>' in smaller medium weight. ACCENT: a single underline in <primary_color>. NO PEOPLE. No clutter. No glow. Premium boutique-consultancy energy."

Save it to /tmp/nano-banana-ads-test.png and open it for me.

Step 5 - Hook me up to /ad-strategy:

If I have /ad-strategy installed, tell me how the batch-generate flow works:

"Once you have an /ad-strategy output file, paste this:
  'Use the Nano Banana skill to generate every static creative listed in <path-to-strategy.md>. Read the Creative Production Plan section, generate one PNG per static angle, save to ./assets/statics/, and open the folder when done.'

Claude reads each static concept and generates 4:5 ad creatives in parallel."

Step 6 - Confirm I'm ready:

Tell me the skill is ready and remind me of the trigger phrases:
- "/nano-banana <prompt>"
- "generate an ad creative for X"
- "make a 4:5 static for X"
- "create a Meta ad image with headline Y"

That's it - ready to generate ad creatives.
```
