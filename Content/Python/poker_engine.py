import random
import itertools

# ============================================================
# Poker Engine — Pure Logic Layer
# No UE dependencies. No 3D asset dependencies.
# Blueprints call this via Execute Python Script nodes.
# ============================================================

SUIT_NAMES = ["Spade", "Heart", "Diamond", "Club"]
RANK_NAMES = ["Two", "Three", "Four", "Five", "Six", "Seven", "Eight",
              "Nine", "Ten", "Jack", "Queen", "King", "Ace"]
HAND_NAMES = ["High Card", "Pair", "Two Pair", "Three of a Kind",
              "Straight", "Flush", "Full House", "Four of a Kind",
              "Straight Flush", "Royal Flush"]


# ---- Deck ----

def create_deck():
    return [(s, r) for s in range(4) for r in range(13)]

def shuffle_deck(cards, seed=None):
    if seed is not None:
        random.seed(seed)
    c = cards[:]
    for i in range(len(c)-1, 0, -1):
        j = random.randint(0, i)
        c[i], c[j] = c[j], c[i]
    return c

def deal_cards(deck, count):
    return deck[:count], deck[count:]


# ---- Card Display ----

def card_short(card):
    s, r = card
    rs = RANK_NAMES[r]
    if rs == "Ten": rs = "10"
    else: rs = rs[0]
    return f"{rs}{SUIT_NAMES[s][0]}"

def hand_to_str(cards):
    return " ".join(card_short(c) for c in cards)

def card_to_dict(card):
    return {
        "suit": card[0], "rank": card[1],
        "short": card_short(card),
        "name": f"{RANK_NAMES[card[1]]} of {SUIT_NAMES[card[0]]}"
    }

def hand_to_dict(cards):
    return [card_to_dict(c) for c in cards]

def cards_from_dict(data):
    return [(c["suit"], c["rank"]) for c in data]


# ---- Hand Evaluation ----

def evaluate_hand(cards):
    if len(cards) <= 5:
        combos = [cards]
    else:
        combos = list(itertools.combinations(cards, 5))

    best_rank, best_tiebreakers, best_combo = -1, [], []

    for combo in combos:
        combo = sorted(combo, key=lambda c: c[1], reverse=True)
        ranks = [c[1] for c in combo]
        suits = [c[0] for c in combo]

        is_flush = len(set(suits)) == 1
        unique_ranks = sorted(set(ranks), reverse=True)

        is_straight, straight_high = False, 0
        if len(unique_ranks) == 5:
            if unique_ranks[0] - unique_ranks[4] == 4:
                is_straight, straight_high = True, unique_ranks[0]
            if unique_ranks == [12, 3, 2, 1, 0]:
                is_straight, straight_high = True, 3  # Ace-5 wheel

        rank_counts = {}
        for r in ranks:
            rank_counts[r] = rank_counts.get(r, 0) + 1
        counts = sorted(rank_counts.values(), reverse=True)

        hand_rank, tiebreakers = -1, []

        if is_flush and is_straight:
            if straight_high == 12:
                hand_rank, tiebreakers = 9, [12]  # Royal Flush
            else:
                hand_rank, tiebreakers = 8, [straight_high]  # Straight Flush
        elif counts == [4, 1]:
            quad_rank = max(rank_counts, key=lambda r: rank_counts[r])
            kickers = sorted([r for r in ranks if r != quad_rank], reverse=True)
            hand_rank, tiebreakers = 7, [quad_rank] + kickers
        elif counts == [3, 2]:
            trio_rank = [r for r, c in rank_counts.items() if c == 3][0]
            pair_rank = [r for r, c in rank_counts.items() if c == 2][0]
            hand_rank, tiebreakers = 6, [trio_rank, pair_rank]
        elif is_flush:
            hand_rank, tiebreakers = 5, ranks
        elif is_straight:
            hand_rank, tiebreakers = 4, [straight_high]
        elif counts == [3, 1, 1]:
            trio_rank = [r for r, c in rank_counts.items() if c == 3][0]
            kickers = sorted([r for r in ranks if r != trio_rank], reverse=True)
            hand_rank, tiebreakers = 3, [trio_rank] + kickers
        elif counts == [2, 2, 1]:
            pairs = sorted([r for r, c in rank_counts.items() if c == 2], reverse=True)
            kicker = [r for r in ranks if r not in pairs][0]
            hand_rank, tiebreakers = 2, pairs + [kicker]
        elif counts == [2, 1, 1, 1]:
            pair_r = [r for r, c in rank_counts.items() if c == 2][0]
            kickers = sorted([r for r in ranks if r != pair_r], reverse=True)
            hand_rank, tiebreakers = 1, [pair_r] + kickers
        else:
            hand_rank, tiebreakers = 0, ranks

        if hand_rank > best_rank or (hand_rank == best_rank and tiebreakers > best_tiebreakers):
            best_rank, best_tiebreakers, best_combo = hand_rank, tiebreakers, combo

    return best_rank, best_tiebreakers, best_combo


def compare_hands(hands):
    results = [(pid, *evaluate_hand(cards)) for pid, cards in hands]
    results.sort(key=lambda r: (r[1], r[2]), reverse=True)
    return results


# ---- AI Decision ----

def ai_decision(hand_cards, community_cards, pot, call_amount, chips, personality):
    all_cards = hand_cards + community_cards
    rank, _, _ = evaluate_hand(all_cards) if len(all_cards) >= 5 else (0, [], [])

    thresholds = {
        "tight":   {"fold": -1, "check": 0, "call": 3, "raise": 6},
        "loose":   {"fold": -1, "check": 0, "call": 1, "raise": 4},
        "balanced":{"fold": -1, "check": 0, "call": 2, "raise": 5},
    }
    t = thresholds[personality]

    if call_amount <= 0:
        if rank >= t["raise"]:
            return ("raise", min(40 + int(random.random() * 60), chips))
        return ("check", 0)
    else:
        if call_amount >= chips:
            return ("call", chips)
        if rank >= t["raise"]:
            raise_total = call_amount + 20 + int(random.random() * 60)
            if raise_total >= chips:
                return ("call", call_amount)
            return ("raise", raise_total)
        elif rank >= t["call"]:
            return ("call", call_amount)
        else:
            return ("fold", 0)


# ---- Game State Machine ----

class PokerGame:
    """Manages one full poker game session."""

    def __init__(self, sb=10, bb=20, start_chips=1000):
        self.sb, self.bb, self.sc = sb, bb, start_chips
        self.dealer_idx = 0
        self.round_num = 0
        self.reset()
        self.game_running = False

    def reset(self):
        self.players = [
            {"id": 0, "name": "You", "type": "human", "chips": self.sc, "hand": [],
             "cur_bet": 0, "folded": False, "all_in": False, "total_bet": 0},
            {"id": 1, "name": "AI_Tight", "type": "tight", "chips": self.sc, "hand": [],
             "cur_bet": 0, "folded": False, "all_in": False, "total_bet": 0},
            {"id": 2, "name": "AI_Loose", "type": "loose", "chips": self.sc, "hand": [],
             "cur_bet": 0, "folded": False, "all_in": False, "total_bet": 0},
            {"id": 3, "name": "AI_Balanced", "type": "balanced", "chips": self.sc, "hand": [],
             "cur_bet": 0, "folded": False, "all_in": False, "total_bet": 0},
        ]
        self.state = "idle"
        self.pot = 0
        self.deck = []
        self.community = []
        self.current_bet_amt = 0
        self.current_player = 0
        self.history = []

    # ---- State access ----

    def get_state(self):
        """Return a dict snapshot of current game state (Blueprint-friendly)."""
        return {
            "round": self.round_num,
            "state": self.state,
            "pot": self.pot,
            "community": [list(c) for c in self.community],
            "community_str": " ".join(card_short(c) for c in self.community),
            "current_bet": self.current_bet_amt,
            "current_player": self.current_player,
            "dealer": self.dealer_idx,
            "players": [{
                "id": p["id"], "name": p["name"],
                "chips": p["chips"],
                "hand": [list(c) for c in p["hand"]] if (p["type"] == "human" or self.state in ("settlement", "idle")) else [],
                "hand_str": hand_to_str(p["hand"]) if (p["type"] == "human" or self.state in ("settlement", "idle")) else "??",
                "folded": p["folded"], "all_in": p["all_in"],
                "cur_bet": p["cur_bet"],
            } for p in self.players],
            "history": self.history[-50:],
        }

    # ---- Internals ----

    def _active(self):
        return [p for p in self.players if not p["folded"] and not p["all_in"]]

    def _all_in(self):
        return [p for p in self.players if not p["folded"]]

    def _next_player(self, idx=None):
        if idx is None:
            idx = self.current_player
        for i in range(1, 5):
            pid = (idx + i) % 4
            p = self.players[pid]
            if not p["folded"] and not p["all_in"]:
                return pid
        return idx

    def _handle_action(self, pid, action, amount=0):
        p = self.players[pid]
        call_amt = max(0, self.current_bet_amt - p["cur_bet"])

        if action == "fold":
            p["folded"] = True
        elif action == "check":
            pass
        elif action == "call":
            amt = min(call_amt, p["chips"])
            p["chips"] -= amt
            p["cur_bet"] += amt
            p["total_bet"] += amt
            self.pot += amt
        elif action == "raise":
            total = min(amount, p["chips"] + p["cur_bet"])
            add = total - p["cur_bet"]
            p["chips"] -= add
            p["cur_bet"] = total
            p["total_bet"] += add
            self.pot += total
            self.current_bet_amt = total

        if p["chips"] == 0:
            p["all_in"] = True

        self.history.append({
            "player": p["name"], "action": action,
            "amount": amount if action in ("raise", "call") else 0,
            "pot": self.pot
        })
        self.current_player = self._next_player(pid)

    def _run_betting(self, max_actions=100):
        """Run betting round. Returns 'ok', active list, timeout, or waiting dict."""
        acts = 0
        while acts < max_actions:
            acts += 1
            active = self._active()
            if len(active) <= 1:
                return active

            if all(p["cur_bet"] >= self.current_bet_amt for p in active):
                for p in self.players:
                    p["cur_bet"] = 0
                return "ok"

            p = self.players[self.current_player]
            if p["folded"] or p["all_in"]:
                self.current_player = self._next_player(self.current_player)
                continue

            if p["type"] == "human":
                return {
                    "waiting": True,
                    "player_idx": self.current_player,
                    "pot": self.pot,
                    "to_call": max(0, self.current_bet_amt - p["cur_bet"]),
                }

            call_amt = max(0, self.current_bet_amt - p["cur_bet"])
            action, amount = ai_decision(
                p["hand"], self.community, self.pot, call_amt, p["chips"], p["type"]
            )
            self._handle_action(p["id"], action, amount)

        return "timeout"

    def _settle(self, active):
        self.state = "settlement"
        if len(active) <= 1:
            active[0]["chips"] += self.pot
            result = {"winner": active[0]["id"], "winner_name": active[0]["name"],
                      "hand_name": "Others folded", "status": "done"}
        else:
            hands = [(p["id"], p["hand"] + self.community) for p in active]
            results = compare_hands(hands)
            wid = results[0][0]
            self.players[wid]["chips"] += self.pot
            result = {"winner": wid, "winner_name": self.players[wid]["name"],
                      "hand_name": HAND_NAMES[results[0][1]], "status": "done"}

        result["state"] = self.get_state()
        self.state = "idle"
        return result

    def _advance_street(self):
        next_map = {"preflop": "flop", "flop": "turn", "turn": "river", "river": "showdown"}
        if self.state not in next_map:
            return self._settle(self._all_in())

        ns = next_map[self.state]
        self.state = ns

        if ns == "flop":
            c, self.deck = deal_cards(self.deck, 3)
            self.community.extend(c)
        elif ns in ("turn", "river"):
            c, self.deck = deal_cards(self.deck, 1)
            self.community.extend(c)
        else:
            return self._settle(self._all_in())

        self.current_player = self._next_player(self.dealer_idx)
        r = self._run_betting()
        if isinstance(r, dict) and r.get("waiting"):
            return self.get_state()

        active = self._all_in()
        if len(active) <= 1:
            return self._settle(active)
        return self._advance_street()

    # ---- Public API ----

    def start_new_hand(self):
        self.round_num += 1
        self.reset()
        self.state = "preflop"
        self.game_running = True

        for p in self.players:
            if p["chips"] <= 0:
                p["chips"] = self.sc

        # Deal
        self.deck = shuffle_deck(create_deck(), random.randint(0, 99999))
        for p in self.players:
            p["hand"], self.deck = deal_cards(self.deck, 2)

        # Blinds
        n = len(self.players)
        sb_idx = (self.dealer_idx + 1) % n
        bb_idx = (self.dealer_idx + 2) % n
        sb_p, bb_p = self.players[sb_idx], self.players[bb_idx]

        sb_amt = min(self.sb, sb_p["chips"])
        sb_p["chips"] -= sb_amt
        sb_p["cur_bet"] = sb_amt
        sb_p["total_bet"] += sb_amt

        bb_amt = min(self.bb, bb_p["chips"])
        bb_p["chips"] -= bb_amt
        bb_p["cur_bet"] = bb_amt
        bb_p["total_bet"] += bb_amt

        self.pot = sb_amt + bb_amt
        self.current_bet_amt = bb_amt
        self.current_player = self._next_player(bb_idx)

        # Start preflop betting
        r = self._run_betting()
        if isinstance(r, dict) and r.get("waiting"):
            return self.get_state()

        active = self._all_in()
        if len(active) <= 1:
            return self._settle(active)
        return self._advance_street()

    def handle_human_action(self, action, amount=0):
        if not self.game_running:
            return {"status": "error", "message": "No game in progress"}

        self._handle_action(self.current_player, action, amount)

        r = self._run_betting()
        if isinstance(r, dict) and r.get("waiting"):
            return self.get_state()

        active = self._all_in()
        if len(active) <= 1:
            return self._settle(active)
        return self._advance_street()

    def auto_play_hand(self):
        """Play a hand with all AI players (no human input needed)."""
        self.round_num += 1
        self.reset()
        self.state = "preflop"

        for p in self.players:
            if p["chips"] <= 0:
                p["chips"] = self.sc

        self.deck = shuffle_deck(create_deck(), random.randint(0, 99999))
        for p in self.players:
            p["hand"], self.deck = deal_cards(self.deck, 2)

        n = len(self.players)
        sb_idx = (self.dealer_idx + 1) % n
        bb_idx = (self.dealer_idx + 2) % n

        sb_amt = min(self.sb, self.players[sb_idx]["chips"])
        self.players[sb_idx]["chips"] -= sb_amt
        self.players[sb_idx]["cur_bet"] = sb_amt

        bb_amt = min(self.bb, self.players[bb_idx]["chips"])
        self.players[bb_idx]["chips"] -= bb_amt
        self.players[bb_idx]["cur_bet"] = bb_amt

        self.pot = sb_amt + bb_amt
        self.current_bet_amt = bb_amt
        self.current_player = self._next_player(bb_idx)

        r = self._run_betting()
        if isinstance(r, dict) and r.get("waiting"):
            return self.get_state()
        active = self._all_in()
        if len(active) <= 1:
            r = self._settle(active)
            self.dealer_idx = (self.dealer_idx + 1) % 4
            return r
        r = self._advance_street()
        self.dealer_idx = (self.dealer_idx + 1) % 4
        return r
