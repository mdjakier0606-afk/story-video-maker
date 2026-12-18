# story-video-maker

A Claude skill that turns a finished story script and its voiceover into a 2D cartoon story video
(9:16 for Facebook, optional 16:9 for YouTube). See `SKILL.md` for how it works.

## Install

Claude Code on your computer:

    git clone https://github.com/mdjakier0606-afk/story-video-maker ~/.claude/skills/story-video-maker

claude.ai: zip this folder and upload it as a skill in Settings.

Needs Node.js 22+, ffmpeg, Python with numpy, and Google Chrome. Check with:

    python3 tools/video.py doctor
