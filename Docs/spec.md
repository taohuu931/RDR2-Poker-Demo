# RDR2 Poker Demo Specification

## Overview

This project recreates the Texas Hold'em mini-game from Red Dead Redemption 2 (Flatneck Station) in Unreal Engine 5. The objective is to deliver a playable demo that demonstrates gameplay implementation, Unreal Engine development capability, AI-assisted engineering workflow, and scene recreation. The project is intended as a technical assessment rather than a commercial-quality game.

---

# Primary Goal

Create a fully playable Texas Hold'em gameplay loop inside an approximate recreation of Flatneck Station.

Completion and playability have higher priority than graphical fidelity.

---

# Success Criteria

The project is considered complete when a user can:

- Launch the project
- Enter the poker table
- Start a poker game
- Play through an entire hand
- Observe AI making legal decisions
- Reach showdown or win by folding
- Receive chip settlement
- Start another round without restarting the game

No crashes or broken gameplay loops should exist.

---

# Functional Requirements

## Scene

Must include:

- Flatneck Station inspired environment
- Poker table
- Chairs
- Lighting
- Basic environmental props

Approximate recreation is acceptable.

---

## Player

Must support:

- Sit at poker table
- View cards
- Select betting actions
- Leave table after game

---

## Texas Hold'em

Must implement:

- Deck creation
- Shuffle
- Card dealing
- Small blind
- Big blind
- Pre-Flop
- Flop
- Turn
- River
- Betting rounds
- Fold
- Check
- Call
- Raise
- All-in (optional if time allows)
- Pot management
- Community cards
- Hand evaluation
- Winner determination
- Chip settlement
- Restart next round

Gameplay correctness is significantly more important than animation quality.

---

## AI

NPCs must:

- Receive cards
- Participate in betting
- Make only legal decisions
- Reach showdown correctly

AI does NOT need advanced strategy.

Simple rule-based behavior is sufficient.

---

## UI

Display:

- Player cards
- Community cards
- Pot
- Current bet
- Player chips
- Current turn
- Available actions
- Winner information

---

## Camera

Support:

- Enter table transition
- Poker gameplay camera
- Reveal community cards
- Return to normal view

Simple camera blends are acceptable.

---

## Audio

Basic sounds only:

- Card dealing
- Chips
- Button click
- Win notification

---

# Non Functional Requirements

Project should:

- Be stable
- Be modular
- Be readable
- Use Blueprint primarily
- Support incremental testing

Optimization is not a priority.

---

# Out of Scope

Do NOT implement:

- Multiplayer
- Save system
- Open world gameplay
- Story missions
- Advanced NPC schedules
- Complex animation systems
- Perfect RDR2 recreation
- Production-ready polish

---

# Technical Constraints

Engine:

- Unreal Engine 5

Language:

- Blueprint first

Development:

- Claude Code
- Unreal MCP

Version Control:

- Git
- GitHub

External assets are allowed whenever they accelerate development.

---

# Priority Order

1. Core gameplay loop
2. Stable poker rules
3. Scene recreation
4. UI
5. Camera
6. Animation
7. Audio
8. Visual polish

Whenever time is limited, higher priority items always win.
