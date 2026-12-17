# Manual: The Library

The Library imports and inspects packages. It is the Library tab beside Files in the Studio, and the **Registry** page on the start page.

| Tab | What it does |
|---|---|
| **Inspect and Import** | **Drop a .formpkg here**, or **Choose File**, or give a path (**Inspect Path**). Inspecting shows the manifest, the **Files** with their **Size** and **SHA-256**, what it **Asks for** in plain words, what it **Adds to the app**, whether it is deterministic, and **Check findings**, without importing anything. **Import as Project** runs the kit's checks (layout, file types, paths, the manifest) and makes it a project; a package that fails them can still be imported to fix it |
| **Compare Builds** | Two builds of a project, or a build and the working files: what changed in the manifest, which files were added, removed or changed, and a line diff of a text file. **Swap** exchanges the two sides |
| **Registry** | The verified extensions in form.ext-registry. form.ext downloads the registry's signed index and checks its signature before it shows anything. Each card has the Verified mark, its app, version, permissions and a link to its source. **Refresh** downloads the index again; the last good copy is kept |

The **Project** menu has **Library: Registry**, **Library: Compare Builds** and **Library: Import .formpkg**. **File, Import .formpkg** opens the same import.

## When the Registry is empty

| It says | What it means |
|---|---|
| This build trusts no registry key yet | The build holds no registry key. The developer setting `registry.developer` reads the index without checking it, and its cards are not marked Verified |
| The registry is private or not published yet | GitHub refused the download. While it is private, set `GITHUB_TOKEN` (or `FORMEXT_GITHUB_TOKEN`) |
| The registry is unreachable | No answer and no copy kept from before |
| Signature mismatch | The index or a package does not match its signature; nothing from it is shown or imported |

The registry address is Preferences, Registry, **Index address** (`registry.url`); `FORMEXT_REGISTRY_URL` overrides it.

Related: [[User-Manual]] · [[Manual-Run-Package-Publish]]
