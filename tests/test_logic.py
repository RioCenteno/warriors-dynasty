"""Small hand-made games that pin down the rules the pipeline relies on."""
from warriors.lineups import Event, period_starters, track
from warriors.possessions import points, possession_ends

H, A = 100, 200


def ev(num, type, action=0, secs=700, p1=0, t1=0, p2=0, t2=0, text="", period=1):
    kind = lambda t: 4 if t == H else 5 if t == A else 0
    return Event(num, type, action, period, secs, text, "", "", kind(t1), p1, t1, kind(t2), p2, t2, 0, 0, 0)


def shot(num, player, team, secs=700, made=True, text="Jump Shot (2 PTS)"):
    return ev(num, 1 if made else 2, 1, secs, player, team, text=text)


def full_team(team, start=1, secs=710):
    return [shot(900 + team + i, team + i, team, secs, made=False) for i in range(start, 6)]


def test_player_subbed_out_first_must_have_started():
    evs = full_team(H, start=2) + [ev(1, 8, 0, 500, 101, H, 106, H)] + full_team(A)
    on, guesses = period_starters(evs, (H, A), {})
    assert on[H] == {101, 102, 103, 104, 105} and not guesses


def test_player_subbed_in_is_not_a_starter():
    evs = full_team(H) + full_team(A) + [ev(1, 8, 0, 500, 101, H, 106, H), shot(2, 106, H, 400)]
    assert 106 not in period_starters(evs, (H, A), {})[0][H]


def test_event_logged_just_before_its_own_sub():
    evs = full_team(H) + full_team(A) + [shot(1, 106, H, 500), ev(2, 8, 0, 500, 101, H, 106, H)]
    assert period_starters(evs, (H, A), {})[0][H] == {101, 102, 103, 104, 105}


def test_bench_technical_does_not_make_a_starter():
    evs = full_team(H) + full_team(A) + [ev(1, 6, 11, 500, 109, H)]
    assert 109 not in period_starters(evs, (H, A), {})[0][H]


def test_missing_starter_comes_from_previous_period_and_is_recorded():
    evs = full_team(H, start=2) + full_team(A)
    on, guesses = period_starters(evs, (H, A), {H: [101, 102, 103, 104, 105]})
    assert 101 in on[H] and guesses[0][0] == H


def test_sub_changes_lineup():
    rows, issues = track(full_team(H) + full_team(A) + [ev(1, 8, 0, 500, 101, H, 106, H)], (H, A))
    assert rows[-1][1][H] == {102, 103, 104, 105, 106} and not issues


def test_truncated_missed_free_throw_scores_nothing():
    assert points(ev(1, 3, 12, text="Free Throw 2 of 2")) == 0
    assert points(ev(1, 3, 12, text="Curry Free Throw 2 of 2 (13 PTS)")) == 1
    assert points(ev(1, 3, 12, text="MISS Curry Free Throw 2 of 2")) == 0


def test_three_pointer():
    assert points(shot(1, 101, H, text="Curry 27' 3PT Jump Shot (3 PTS)")) == 3


def test_and_one_is_one_possession():
    evs = [shot(1, 101, H), ev(2, 6, 2, 700, 201, A), ev(3, 3, 10, 700, 101, H, text="Free Throw 1 of 1 (3 PTS)")]
    assert possession_ends(evs, (H, A)) == [None, None, H]


def test_offensive_rebound_keeps_the_possession():
    evs = [shot(1, 101, H, made=False), ev(2, 4, 0, 699, 102, H), shot(3, 102, H, 698)]
    assert possession_ends(evs, (H, A)) == [None, None, H]


def test_defensive_rebound_ends_it():
    evs = [shot(1, 101, H, made=False), ev(2, 4, 0, 699, 201, A)]
    assert possession_ends(evs, (H, A)) == [None, H]


def test_technical_free_throw_does_not_end_a_possession():
    assert possession_ends([ev(1, 3, 16, text="Free Throw Technical (1 PTS)", p1=101, t1=H)], (H, A)) == [None]
