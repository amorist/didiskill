#!/usr/bin/env bash
# didiskill 版本检查：读官方 UPDATE.json，与本地版本比较，有新版本才输出一行提醒。
#
# 用法：
#   bash check-update.sh <本地版本>
#
# 约束（与 dbskill 的入口约定一致）：
#   - 24 小时内只发起一次网络请求，时间戳缓存在 ~/.didiskill/update_check_at
#   - 无输出即无更新；任何失败都静默退出 0，绝不阻塞业务
#   - 只负责「说出来」，不执行更新；更新由用户确认后进行

set -u

local_version="${1:-}"
[ -n "$local_version" ] || exit 0

cache_dir="${HOME}/.didiskill"
stamp="${cache_dir}/update_check_at"
mkdir -p "$cache_dir" 2>/dev/null || exit 0

now="$(date +%s 2>/dev/null || echo 0)"
if [ -f "$stamp" ]; then
  last="$(cat "$stamp" 2>/dev/null || echo 0)"
  case "$last" in ''|*[!0-9]*) last=0 ;; esac
  if [ "$now" -gt 0 ] && [ $((now - last)) -lt 86400 ]; then
    exit 0
  fi
fi

url="${DIDISKILL_UPDATE_URL:-https://raw.githubusercontent.com/amorist/didiskill/main/UPDATE.json}"
tmp="$(mktemp 2>/dev/null)" || exit 0
trap 'rm -f "$tmp"' EXIT

curl -fsSL --connect-timeout 3 --max-time 6 "$url" -o "$tmp" 2>/dev/null || exit 0
[ -s "$tmp" ] || exit 0

remote_version="$(sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$tmp" | head -n 1)"
notice="$(sed -n 's/.*"notice"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$tmp" | head -n 1)"
[ -n "$remote_version" ] || exit 0

# 记录本次检查时间（无论是否有新版，都节流 24 小时）
printf '%s' "$now" > "$stamp" 2>/dev/null || true

# 语义化比较：remote > local 才算新版本
cmp="$(printf '%s\n%s\n' "$local_version" "$remote_version" | awk '
  function norm(v,   a,n,i,s) { n = split(v, a, /[.-]/); s = 0;
    for (i = 1; i <= 3; i++) s = s * 1000 + (a[i] + 0); return s }
  NR == 1 { l = norm($0) } NR == 2 { r = norm($0) }
  END { if (r > l) print "newer"; else print "same" }')"

[ "$cmp" = "newer" ] || exit 0

if [ -n "$notice" ]; then
  printf 'didiskill 有新版本 %s（当前 %s）：%s。回复 1 更新\n' "$remote_version" "$local_version" "$notice"
else
  printf 'didiskill 有新版本 %s（当前 %s）。回复 1 更新\n' "$remote_version" "$local_version"
fi
exit 0