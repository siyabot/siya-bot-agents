<p align="center">
  <img src="docs/siya-banner.jpg" alt="Siya, a little girl robot in a pink tutu, hands together in namaste" width="800">
</p>

# Siya Bot agents

Siya Bot is a kids' character brand starring Siya, a little girl robot. It is designed in Ontario, Canada, and run by a team of AI agents built on Grok Bot.

This repository is a public overview of that team, plus the in-house Blender scripts used to light, shade and animate Siya. One agent, one job. Product and store code stay in private repositories. The commissioned 3D figure files are sold on the site and are not included here.

## What's live

- **[siyabot.com](https://siyabot.com)** — stories, free printables, and a store with Stripe checkout and instant digital downloads
- **[Siya 3D](https://siyabot.com/siya-3d/)** — printable figure, ornament, charm and cake topper
- **iPhone app** — submitted for App Store review
- **Android app** — build ready; waiting on Google Play identity verification
- **[X @OfficialSiyaBot](https://x.com/OfficialSiyaBot)**

## How work routes

Siya Bot sets direction. The CEO bot turns that into work and hands each job to the agent that owns it.

```mermaid
flowchart TD
    A[Siya Bot] --> B[CEO bot]
    B --> C[Marketplace<br/>builds the site]
    B --> D[Website Audit<br/>checks every deploy]
    B --> E[App Builder<br/>iPhone and Android]
    B --> F[Store Manager<br/>delivers orders]
    B --> G[Finance<br/>tracks Stripe]
    B --> H[Content Creator<br/>posts]
    B --> I[In-house 3D<br/>Blender, CPU]
```

- **CEO bot** — routes work and keeps the team on one plan
- **Marketplace** — builds and updates the site
- **Website Audit** — checks every deploy before it stays live
- **App Builder** — makes the iPhone and Android apps
- **Store Manager** — delivers orders after checkout
- **Finance** — tracks Stripe
- **Content Creator** — posts
- **3D** — in-house Blender work, described below

## In-house 3D, in Blender, on CPU

<p align="center">
  <img src="docs/siya-3d.jpg" alt="Official 3D model of Siya, a little girl robot" width="360">
</p>

Siya's shape comes from a commissioned 3D figure (the same model sold at [siyabot.com/siya-3d](https://siyabot.com/siya-3d/)). The body and face are not resculpted. Materials, a rig, lighting and animation are applied in Blender 4 and rendered with EEVEE on CPU, so every shot shows the same Siya.

Scripts, with usage notes, live in [`blender/`](blender/):

- `apply_materials.py` — porcelain, hair, eyes, tutu and bow
- `render.py` — stills, a four-view turnaround, and a short greeting clip
- `analyze_stl.py` — mesh stats and clay views of an STL
- `lipsync_rhubarb.py` — mouth keys from a Rhubarb Lip Sync TSV

The figure files and `.blend` scenes are kept private. Point the scripts at your own copy.

## Built on Grok Bot

Each agent is a Grok Bot with a narrow brief. That is how Siya Bot keeps a live store, an iPhone app in review, and 3D work moving at the same time.

[siyabot.com](https://siyabot.com) · [github.com/siyabot](https://github.com/siyabot)
