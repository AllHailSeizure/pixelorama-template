extends Node


func _enter_tree() -> void:
	var api = get_node_or_null("/root/ExtensionsApi")
	if api:
		var plugin_id := scene_file_path.get_base_dir().get_file()
		print("%s enabled (Pixelorama API %d)" % [plugin_id, api.get_api_version()])


func _exit_tree() -> void:
	# Remove any tools, menus, or signal connections registered by this plugin.
	pass
