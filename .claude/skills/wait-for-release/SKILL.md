---
name: wait-for-release
description: Watch for the next Claude Code release and alert when it ships
---

# Wait for Release

Monitor for the next Claude Code version and alert the user when it's available.

## Context

Latest version with content:
!bash grep -h 'version_number' releases/*_blog.md | sed 's/.*"\(.*\)"/\1/' | sort -t. -k1,1n -k2,2n -k3,3n | tail -1

## Steps

1. **Start the watcher with Monitor.**
   Run `scripts/watch_for_new_version <latest_version>` using the Monitor tool
   (use the version from the Context section above) so you receive stdout
   events. Tell the user:
   - What version you're watching after
   - That the script checks every 5 minutes
   - That it will play a sound alert when a new version is found
   - That you'll let them know as soon as you see the notification

3. **When you receive a `NEW_VERSION_DETECTED` event from the Monitor:**
   - Immediately tell the user the new version number and where it was found
   - Ask the user to confirm they've heard the alert
   - Once they confirm, stop the Monitor process to silence the repeating sound
   - Ask if they'd like to run the release workflow for the new version
