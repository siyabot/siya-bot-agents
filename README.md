<p align="center">
  <img src="docs/siya-banner.jpg" alt="Siya, a little girl robot in a pink tutu, hands together in namaste" width="800">
</p>

# Siya Bot agents

Siya Bot is a kids' character brand starring Siya, a little girl robot. Based in London, Ontario, it is run by a team of AI agents built on Grok Bot.

This repository is a public overview of that team. One agent, one job. Product and store code stay in private repositories.

## What's live

- **[siyabot.com](https://siyabot.com)** — the store, with Stripe checkout and instant digital downloads
- **iPhone app** — in TestFlight and submitted for App Store review
- **Android app** — build ready for Google Play
- **[X @OfficialSiyaBot](https://x.com/OfficialSiyaBot)**

## How work routes

The founder sets direction. The CEO bot turns that into work and hands each job to the agent that owns it.

```mermaid
flowchart TD
    A[Founder] --> B[CEO bot]
    B --> C[Marketplace<br/>builds the site]
    B --> D[Website Audit<br/>checks every deploy]
    B --> E[Store Manager<br/>delivers orders]
    B --> F[Finance<br/>tracks Stripe]
    B --> G[Content Creator<br/>posts]
    G --> H[3D animation experiments<br/>Wan2.2 image-to-video in ComfyUI]
```

- **CEO bot** — routes work and keeps the team on one plan
- **Marketplace** — builds and updates the site
- **Website Audit** — checks every deploy before it stays live
- **Store Manager** — delivers orders after checkout
- **Finance** — tracks Stripe
- **Content Creator** — posts, and runs the video experiments below

## 3D animation experiments

<p align="center">
  <img src="docs/siya-3d.jpg" alt="Official 3D model of Siya, a little girl robot" width="360">
</p>

We test short 3D clips of Siya on rented GPUs, using Wan2.2 image-to-video in ComfyUI. These are experiments, not a finished production pipeline.

## Built on Grok Bot

Each agent is a Grok Bot with a narrow brief. That is how a small founder team keeps a live store, an iPhone app in review, and content moving at the same time.

[siyabot.com](https://siyabot.com) · [github.com/siyabot](https://github.com/siyabot)
