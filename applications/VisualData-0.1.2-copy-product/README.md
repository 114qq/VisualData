# #69 · Product handoff

Extract the application and tests from #71 onto #66, excluding the clipboard QA suite. Windows x64, Godot 4.6.3 headless, VDCODE_PYTHON and isolated profile. Each log corresponds to godot --headless --path godot/VDCodePrompt --quit-after 8500 --script res://tests/test_NAME.gd where NAME precedes -split. The test helper does not access the personal clipboard. Five local software regressions. Rebuild both packages and re-pin #68 on this commit before claiming external clipboard evidence. Prior timings remain historical.
