# Moi cho doi trong cac ham co san cua supervisor.rs: (cu, moi), moi cap dung mot lan. Trinh tu lenh khong doi.
THAY=[
('json!(io.running(st.tunnel_pid, &TUNNEL_IMAGES))','json!(io.running(st.live_tunnel(io), &TUNNEL_IMAGES))'),
('let runs = io.running(old.tunnel_pid, &TUNNEL_IMAGES) || bridge_runs(io, old.mcp_pid);','let runs = io.running(old.live_tunnel(io), &TUNNEL_IMAGES) || bridge_runs(io, old.live_bridge(io));'),
('let (mut bridge, mut tunnel) = (0, 0);','let (mut bridge, mut tunnel) = (HostState::default(), HostState::default());'),
('let tried = bridge_runs(io, before.mcp_pid);','let tried = bridge_runs(io, before.live_bridge(io));'),
('if !tried && bridge_runs(io, now.mcp_pid) {','if !tried && bridge_runs(io, now.live_bridge(io)) {'),
('io.stop_bridge(now.mcp_pid, old_port, &now.local_secret, opts.force)?;\n        bridge = now.mcp_pid;','io.stop_bridge(now.live_bridge(io), old_port, &now.local_secret, opts.force)?;\n        bridge = now;'),
('io.kill(now.tunnel_pid, &TUNNEL_IMAGES);\n        tunnel = now.tunnel_pid;','io.kill(now.live_tunnel(io), &TUNNEL_IMAGES);\n        tunnel = now;'),
('while bridge_runs(io, bridge) || io.running(tunnel, &TUNNEL_IMAGES) {','while bridge_runs(io, bridge.live_bridge(io)) || io.running(tunnel.live_tunnel(io), &TUNNEL_IMAGES) {'),
('tunnel PID {})", bridge, tunnel));','tunnel PID {})", bridge.mcp_pid, tunnel.tunnel_pid));'),
('if st.mcp_pid == bridge {','if st.mcp_pid == bridge.mcp_pid {'),
('if st.tunnel_pid == tunnel {','if st.tunnel_pid == tunnel.tunnel_pid {'),
('io.stop_bridge(bridge, port, &st.local_secret, force)?;','io.stop_bridge(st.live_bridge(io), port, &st.local_secret, force)?;'),
('io.kill(tunnel, &TUNNEL_IMAGES);','io.kill(forgotten.live_tunnel(io), &TUNNEL_IMAGES);'),
('(direct || io.running(st.tunnel_pid, &TUNNEL_IMAGES));','(direct || io.running(st.live_tunnel(io), &TUNNEL_IMAGES));'),
('if io.running(seen, &TUNNEL_IMAGES) {','if io.running(st.live_tunnel(io), &TUNNEL_IMAGES) {'),
('    let pid = child.id();\n    let (mut rec','    let pid = child.id();\n    let start = io.started(pid);\n    let (mut rec'),
('                    st.tunnel_pid = pid;\n','                    (st.tunnel_pid, st.tunnel_start_id) = (pid, start.clone());\n'),
('                Ok(st) if st.tunnel_pid != pid => return child.kill(),','''                // The same PID with another start is an old record, not this process.
                Ok(st) if st.tunnel_pid != pid || !["", &start].contains(&st.tunnel_start_id.as_str()) => return child.kill(),'''),
('        // Keep a process that somebody else recorded meanwhile.\n','''        // A new host may have recorded the PID of the one that has just ended.
        let bridge_again = st.mcp_start_id != bridge.mcp_start_id && st.mcp_pid == bridge.mcp_pid;
        let tunnel_again = st.tunnel_start_id != tunnel.tunnel_start_id && st.tunnel_pid == tunnel.tunnel_pid;
        if bridge_again && bridge_runs(io, st.live_bridge(io)) || tunnel_again && io.running(st.live_tunnel(io), &TUNNEL_IMAGES) {
            return Err("Another command has just started a host; run this command again".to_string());
        }
        // Keep a process that somebody else recorded meanwhile.
'''),
('        st.mcp_pid = std::process::id();\n        Ok(true)','        (st.mcp_pid, st.mcp_start_id) = (std::process::id(), io.started(std::process::id()));\n        Ok(true)'),
]
