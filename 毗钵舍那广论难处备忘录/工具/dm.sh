#!/usr/bin/env bash
# Dharmamitra 研究工具（全藏 BM25 检索 + MITRA 词典），已修补为经会话代理访问。
#   dm.sh search 段号 '藏文短语' ['藏文短语2' ...]   查引文出处、平行文（附梵/汉/英对应）
#   dm.sh dict   段号 '词1' ['词2' ...]              查 MITRA 词典（含汉译用例统计）
# 预算：每个“段号”3 次检索 + 3 次词典（每次可批量多词）。段号用本卷单元号，如 345-03。
cmd="$1"; pid="$2"; shift 2
exec python3 /home/user/dharmamitra/dharmamitra-claude-code-agent/scripts/research.py "$cmd" --passage "$pid" --lang bo "$@"
