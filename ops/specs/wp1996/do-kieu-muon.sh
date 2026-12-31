#!/usr/bin/env bash
# Mỗi kiểu một kho nguồn `a` và một kho `b`. Đổi tên `a`, so `git count-objects -v` của `b` trước và sau, rồi trả tên cũ.
# BAT: phép so thấy khác. SOT: không thấy. Cột cuối là mã thoát của `git log` ở `b` lúc `a` vắng.
set -u
T=$(mktemp -d); cd "$T"; export GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=a GIT_AUTHOR_EMAIL=a@a GIT_COMMITTER_NAME=a GIT_COMMITTER_EMAIL=a@a
do_() { git -C "$1" --git-dir="${2:-.git}" count-objects -v 2>/dev/null; echo "rc=$?"; }
moi() { cd "$T"; mkdir "$1"; cd "$1"; git init -q a; (cd a; for i in 1 2 3; do echo $i>f; git add f; git commit -qm $i; done; git gc -q); }
thu() { t=$(do_ b "${2:-.git}"); mv a a.cho; s=$(do_ b "${2:-.git}"); git -C b --git-dir="${2:-.git}" log --oneline >/dev/null 2>&1; r=$?; mv a.cho a; u=$(do_ b "${2:-.git}")
  [ "$t" = "$s" ] && k=SOT || k=BAT; [ "$t" = "$u" ] && h=nhu-cu || h=LECH; echo "$1: $k, tra ten: $h, log rc=$r"; }
moi 01; git clone -q --shared a b; thu shared
moi 02; git clone -q --shared a m; git clone -q --shared m b; thu bac-cau
moi 03; git clone -q --shared --separate-git-dir meta a b; thu gitfile
moi 04; mv a/.git/objects kho; ln -s ../../kho a/.git/objects; git clone -q --shared a b; thu symlink-objects
moi 05; mv a/.git that; ln -s ../that a/.git; git -C a worktree add -q --detach ../b; echo "gitdir: $T/05/a/.git/worktrees/b">b/.git; thu worktree-qua-symlink
moi 06; git -C a worktree add -q --detach ../b; thu worktree
moi 07; git clone -q a b; mv b/.git/objects/pack p0; ln -s ../../../a/.git/objects/pack b/.git/objects/pack; thu symlink-pack
moi 08; git clone -q --shared a b; git -C b checkout -q --orphan z; git -C b commit -qm rieng; thu chi-lich-su-cu-la-muon
moi 09; git clone -q --shared --bare a b; thu bare .
moi 10; git clone -q --shared a b; echo '../../../a/.git/objects'>b/.git/objects/info/alternates; thu alternates-tuong-doi
moi 11; mkdir b; ln -s ../a/.git b/.git; thu symlink-git
moi 12; git clone -q --reference a a b; thu reference
moi 13; git clone -q a b; thu doi-chung-khong-muon
