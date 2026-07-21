# RDR2 Poker Demo Development Design

## Development Philosophy

The project follows an iterative vertical-slice workflow.

Never attempt to build everything simultaneously.

Every feature should be completed in a playable state before moving to the next.

Claude Code should always generate small, independently testable tasks.

## Core Philosophy: Logic Layer vs Presentation Layer Separation

**先跑通逻辑，再挂表现。**

Every feature is built as two independent layers:

```
Logic Layer (Data/Logic)
├── Data (enums, structs, arrays)
├── State machine (round flow, betting turns)
├── Algorithms (shuffle, hand evaluation, AI decision)
├── Pure logic output ("who won", "who acts next", "raise how much")
└── → Broadcast results via Event Dispatchers

Presentation Layer — filled later when assets arrive
├── Animation (deal animation, chip movement)
├── Sound (shuffle, chips, button click)
├── VFX (table glow, winner highlight)
└── → Listen to Event Dispatchers, mount when assets exist
```

**Rules:**
- Logic layer is written as pure-functional subsystems with **zero dependency on 3D assets**
- Logic outputs travel through **Event Dispatchers** / **Interfaces** (e.g. `OnPlayerRaise(int32 Amount)`)
- Presentation layer leaves the Dispatcher bindings **empty** — logic flow is never blocked
- When 3D assets (AnimBP, skeletal meshes, Sound Cues) arrive, bind them to existing Dispatchers — **logic layer unchanged**
- Example: AI decides to raise → `OnAIAction(EFoldCheckCallRaise, Amount)` fires → currently unbound → logic continues → bind animation later

**Why:** The entire game loop can be tuned and stabilized with zero animator, zero audio, and zero art. The presentation layer is pluggable — add it anytime without touching core logic. **When you fill in assets, you only bind Dispatchers, not rewrite logic.**

---

# Overall Architecture

Game

+-- Scene
+-- Poker Table Interaction
+-- Poker Game Manager
+-- Turn Manager
+-- Betting System
+-- Card System
+-- Hand Evaluation
+-- AI Decision System
+-- UI
+-- Camera
+-- Audio

Each module should remain as independent as possible.

---

# Recommended Folder Structure

Content/

    Blueprint/
        Core/
        Poker/
        Characters/
        UI/
        Camera/

    Maps/

    Art/

    Audio/

    Materials/

    Widgets/

    Data/

---

# Development Phases

## Phase 1

Project Foundation

Deliverables:

- Create UE5 project
- Configure source control
- Basic folder structure
- Main level
- Input mapping
- Basic player controller

Definition of Done:

Project launches successfully.

---

## Phase 2

Scene

Deliverables:

- Flatneck Station blockout
- Poker table
- Chairs
- Lighting
- Navigation

Definition of Done:

Player can walk into the station.

---

## Phase 3

Interaction

Deliverables:

- Sit at table
- Camera switch
- Lock player movement
- Start poker game

Definition of Done:

Player enters poker mode.

---

## Phase 4

Card System

Deliverables:

- Card struct
- Deck generation
- Shuffle
- Deal cards
- Community cards

Definition of Done:

Cards can be dealt correctly every round.

---

## Phase 5

Gameplay Manager

Responsibilities:

- Round state
- Dealer
- Pot
- Betting order
- Round transition

Recommended State Machine

Idle

->

Start Round

->

Deal Hole Cards

->

PreFlop

->

Flop

->

Turn

->

River

->

Showdown

->

Settlement

->

Next Round

---

## Phase 6

Betting System

Implement:

- Check
- Call
- Raise
- Fold

Track:

- Pot
- Current Bet
- Player Chips

Definition of Done:

One full betting round works.

---

## Phase 7

Hand Evaluation

Implement:

High Card

Pair

Two Pair

Three of a Kind

Straight

Flush

Full House

Four of a Kind

Straight Flush

Royal Flush

Prefer a data-driven evaluator rather than hardcoding every comparison.

Definition of Done:

Correct winner can always be determined.

---

## Phase 8

NPC AI

Rule-based implementation.

Decision factors may include:

- Current bet
- Hand strength
- Random weight
- Remaining chips

Avoid behavior trees.

Keep AI deterministic and simple.

---

## Phase 9

UI

Widgets:

Main HUD

Player Cards

Community Cards

Pot

Current Turn

Buttons

Winner Panel

UI should read game state directly from Poker Game Manager.

---

## Phase 10

Camera

Implement:

Table Camera

Player Camera

Community Card Focus

Winner Camera

Prefer Camera Blend rather than Sequencer.

---

## Phase 11

Audio

Hook sound events to:

Deal

Bet

Chip movement

Winner

UI click

---

## Phase 12

Polish

Animation

Lighting

Materials

Particles

Bug fixing

Only begin this phase after gameplay is complete.

---

# Blueprint Responsibilities

PokerGameManager

Owns:

- Round state
- Dealer
- Pot
- Active players
- Turn flow

PokerPlayer

Owns:

- Chips
- Hand
- Current bet
- Fold state

PokerDeck

Owns:

- Deck
- Shuffle
- Draw

HandEvaluator

Owns:

- Ranking
- Winner comparison

PokerAI

Owns:

- Decision generation

PokerUI

Owns:

- Display only

Never put gameplay logic inside Widgets.

---

# Claude Code Workflow

For every task:

1. Read current project state.

2. Plan the smallest implementation.

3. Modify only affected files.

4. Compile.

5. Fix Blueprint errors.

6. Verify feature manually.

7. Commit.

Avoid large-scale refactoring unless explicitly requested.

---

# Unreal MCP Workflow

Claude Code should use Unreal MCP to:

- Create Blueprint assets
- Create folders
- Edit Blueprint graphs
- Create Widgets
- Place Actors
- Configure Components
- Compile Blueprints
- Inspect Blueprint errors

Avoid manual asset creation whenever Unreal MCP supports automation.

---

# Git Workflow

Feature Branch

->

Small Commit

->

Manual Test

->

Merge

Commit messages should describe completed gameplay features instead of implementation details.

Example:

feat: implement poker deck

feat: add betting system

fix: resolve showdown winner bug

---

# Development Rules

Always keep the project in a runnable state.

Never break existing gameplay.

Never optimize prematurely.

Implement gameplay first.

Polish last.

When uncertain, choose the implementation with the highest probability of working within the remaining deadline.
