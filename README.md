# Pixelorama Plugin Template

A GitHub template for a Pixelorama 1.2.4 extension. The included example writes a message to Pixelorama's log when you enable it. Each repo made from this template builds its own installable ZIP and PCK.

## Start a Plugin

1. On GitHub, choose **Use this template → Create a new repository**. Name the new repo and clone it.
2. Before opening the project in Godot, rename `src/Extensions/ExamplePlugin/` to your plugin ID. For example, use `src/Extensions/EZGradient/` for EZGradient.
3. In that folder's `extension.json`, set `name` to the exact folder name. Set `display_name` to the name artists should see, then update the description and author.
4. Open `project.godot` in Godot and commit the `.uid` files the editor generates in your new repo. Pixelorama loads `Main.tscn` when the extension is enabled. Register tools or menus in `Main.gd` and remove them in `_exit_tree()`.

## Build and Install

Install Python 3.8 or newer and the Godot 4.7.1 editor. Put the Godot executable on `PATH` as `godot`, or set the `GODOT` environment variable to its full path. [Godot 4.7.1 downloads](https://godotengine.org/download/archive/4.7.1-stable/)

Run the build from the repository root.

```sh
python build.py
```

The build imports the project's resources and writes `dist/<plugin ID>.zip`. Keep that filename when distributing the plugin. Pixelorama uses it to locate the manifest inside the archive.

In Pixelorama, open **Edit → Preferences → Extensions**, add the ZIP, and enable the extension. The unmodified starter writes `ExamplePlugin enabled (Pixelorama API 10)` to the log. A renamed plugin writes its own ID.

The starter targets extension API 10. Check the API version when moving to a different Pixelorama release. [Pixelorama 1.2.4](https://github.com/Orama-Interactive/Pixelorama/releases/tag/v1.2.4) · [API source for this release](https://github.com/Orama-Interactive/Pixelorama/blob/v1.2.4/src/Autoload/ExtensionsApi.gd) · [Extension authoring guide](https://pixelorama.org/extension_system/extension_basics/)

## Continuous Integration

GitHub Actions builds the ZIP and PCK and starts the ZIP in Pixelorama 1.2.4. The smoke test reads the plugin name from its manifest and checks that a registered tool has a scene in the plugin folder. The untouched ExamplePlugin only checks that the extension loads, because it has no tool. Once you rename it, the check expects a tool.

## Releasing

In GitHub, open **Actions → Release → Run workflow**, choose the repository's default branch, and enter a version tag such as `v0.1`. The workflow requires passing CI for that commit, builds the ZIP and PCK, creates the tag, and publishes both packages with their SHA-256 checksums. Use the PCK and its checksum for the Pixelorama Extension Explorer catalog.

The [shared EZ catalog](https://github.com/AllHailSeizure/pixelorama-template/blob/catalog/extension_repository.md) lists the plugins to check. The template repo refreshes it hourly. To add a plugin, add its entry and release PCK URL to that file. **Actions → Refresh extension catalog** can refresh the shared file on demand.
