# PixelStudio

Provide a lightweight in-browser drawing and image composition tool.

## Overview and existing setup

Canvas drawing editor with brush controls, image import, text, undo and PNG export.

## Run locally
Serve the repository with a static HTTP server, or open index.html for basic functionality. 

## Deploy on Vercel
Import this repository, select Other as the framework preset, leave build and install commands empty, and serve the repository root. No dependencies or environment variables are required.

## Scope
Browser-only prototype. No server, account system, shared database or cloud synchronization. Browser end-to-end tests and live deployment have not been performed.

## Technology stack

HTML, CSS, JavaScript, Canvas API and browser file APIs.

## System architecture

```mermaid
flowchart TD
    N0["Drawing input / image import"] --> N1
    N1["Canvas rendering"] --> N2
    N2["Brush and text controls"] --> N3
    N3["Undo history"] --> N4
    N4["PNG file export"]
```

## Application workflow

```mermaid
flowchart LR
    N0["Open canvas"] --> N1
    N1["Draw with selected brush"] --> N2
    N2["Import sample image or add text"] --> N3
    N3["Undo an edit if needed"] --> N4
    N4["Export as PNG"]
```

## How to use

1. Open canvas.
2. Draw with selected brush.
3. Import sample image or add text.
4. Undo an edit if needed.
5. Export as PNG.

## Project structure

```text
pixelstudio/
├── README.md
└── index.html
```

## Suggested verification checklist

- [ ] Test brush colors and stroke size.
- [ ] Import a sample image and add text.
- [ ] Test undo and download the PNG.

This is a reproducible checklist for local verification; the documentation update does not claim that these tests were executed.

## Repository and portfolio

[Source code](https://github.com/Harsh496-rajput/pixelstudio) · [Harsh Raj portfolio](https://www.harshrajportfolio.in/)
