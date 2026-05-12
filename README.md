# Nano Banana Skill

> 1 Claude Code skill for generating high-quality images at any aspect ratio using Google's Gemini 3 Pro Image Preview (Nano Banana Pro)

## What It Does

Turn Claude Code into an image studio. Describe what you want (or hand it a headshot + brief) and it generates production-ready images at any aspect ratio - thumbnails, ad creatives, social covers, banners, posters, hero images, blog visuals, anything.

- Native aspect ratios: `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`
- Smart platform presets - say "Facebook cover" or "Instagram story" and it picks the right ratio + crop
- Optional headshot mode - drop in your face and it composes you into the image
- Reference image support - logos, products, prior versions, style examples
- Iterates on previous outputs by passing them back as references

## Installation

```bash
git clone https://github.com/bosar-academy/cc-nano-banana.git
cd cc-nano-banana
./install.sh --all
```

The installer also creates a Python venv inside the skill folder and installs `google-genai` + `pillow` so the script runs in isolation.

## Required API Keys

`GEMINI_API_KEY` - get one free at https://aistudio.google.com/apikey

Drop it into `~/.claude/skills/nano-banana/.env` after install (the onboarding flow will prompt you).

## Usage

```
/nano-banana Make me a LinkedIn banner with the headline "Scale Without Hiring"
/nano-banana Generate a 9:16 Instagram story cover for my AI consulting newsletter
/nano-banana Create a YouTube thumbnail with my headshot on the right and "I Fired My Sales Team" on the left
/nano-banana Iterate on the last image - move the logo to the bottom-right and add more contrast
```

## License

MIT
