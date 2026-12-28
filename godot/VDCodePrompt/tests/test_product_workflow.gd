extends SceneTree

const DesktopWorkflowChecks := preload("res://tests/desktop_workflow_checks.gd")

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var checks := DesktopWorkflowChecks.new()
	root.add_child(checks)
	var failures := await checks.run()
	quit(0 if failures == 0 else 1)
