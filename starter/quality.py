from lib.types import BatchAction, RuleResult, RuleSpec


def summarize_rule(rule: RuleSpec, eligible_count: int, bad_ids: list[str]) -> RuleResult:
    """Nhận đặc tả rule, số đơn vị đủ điều kiện và danh sách ID lỗi có thể lặp.
    Trả RuleResult có ID chuẩn hóa, tỷ lệ đạt, outcome, severity và action.
    Mẫu số 0 cho NO_DATA và tỷ lệ None. Báo lỗi nếu số ID lỗi phân biệt vượt mẫu số.
    Q01 có 2/3 đơn vị lỗi, tỷ lệ đạt là 1/3. Q06 có 1/20 đơn vị lỗi vẫn đạt 0,95.

    Khi bị kẹt, xem docs/PSEUDOCODE.md và Ch2 s9–s19 và Ch3 s20–s31.
    """
    bad = sorted(set(bad_ids))
    if eligible_count < 0 or len(bad) > eligible_count:
        raise ValueError("Invalid eligible count")
    if eligible_count == 0:
        return RuleResult(rule.rule_id, 0, bad, None, "NO_DATA", rule.severity,
                          "WARN" if rule.severity == "WARN" else "HOLD")
    good = eligible_count - len(bad)
    outcome = "PASS" if good * 100 >= rule.threshold * eligible_count else "FAIL"
    return RuleResult(rule.rule_id, eligible_count, bad, good / eligible_count,
                      outcome, rule.severity, "PASS" if outcome == "PASS" else rule.action)


def decide_action(results: list[RuleResult]) -> BatchAction:
    """Nhận danh sách RuleResult của cùng lô.
    Trả BatchAction nghiêm trọng nhất theo thứ tự của rule.
    Danh sách rỗng trả PASS.
    Một kết quả WARN và một kết quả QUARANTINE cho action QUARANTINE.

    Khi bị kẹt, xem docs/PSEUDOCODE.md và Ch2 s9–s19 và Ch3 s20–s31.
    """
    levels = ["PASS", "WARN", "QUARANTINE", "HOLD"]
    return max((r.action for r in results), key=levels.index, default="PASS")
