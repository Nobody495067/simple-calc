<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.

## What Lovable manages

Rules outside this block are the project's own. Change the pieces below in
Lovable, not by hand. With the [Lovable MCP](https://mcp.lovable.dev)
connected, `send_message` asks Lovable to do it; otherwise ask the user to
use the editor.

- **Database.** Do not add or edit `supabase/migrations/` or `drizzle/`.
  Ask Lovable to change the schema.
- **Generated files.** Do not edit a file whose header says it is automatically
  generated.
- **AI gateway.** Keep model calls on Lovable's gateway, and keep
  `LOVABLE_API_KEY` out of browser code.
- **Connectors.** Lovable provides native connectors. `list_connectors` shows
  which are enabled; `add_connector` only returns the dashboard link. When a
  connector is enabled, calls go through the connector gateway and need
  `LOVABLE_API_KEY`. When Lovable does not provide one, users can bring their
  own key and store it in Secrets.
- **Secrets.** Lovable manages them. Do not put secret values in the repo.
<!-- LOVABLE:END -->

- Export the public calculator through TanStack prerendering and deploy only `dist/client` to GitHub Pages; static hosting cannot run the server bundle.
- Derive app asset paths from Vite's deployment base and pass the library directory explicitly into the about:blank popup; repository sites must not fetch manifests from the domain root.
- Preserve the library's original remote base for existing games while resolving manifests against the local library directory; the game payloads are not part of this repository.
- Resolve new `./additions/` launcher paths against the local library directory; isolated static launchers keep upstream game-specific startup fixes from changing existing games.
- Keep the official Julius browser release and its AGPL license together, with its matching source linked; proprietary Caesar III data must be supplied by the player.
- Store new artwork as asset pointers with absolute Lovable serving URLs in the art manifest; GitHub Pages has no Lovable asset-serving endpoint.
- Identify added games in the New Games filter by manifest path, with accent-insensitive title aliases; changing a display name must not hide the game.
- Parse music and video links against explicit service host allowlists before assigning embedded player URLs; arbitrary pasted URLs must not become iframe sources.
- Keep publisher game titles and categories in `public/calc/action-games.json`, keyed by the manifest embed URL; opaque publisher IDs must not become display names or break category filters.
- Keep official itch.io incremental embeds and titles in `public/calc/incremental-games.json`, merged into the library metadata map; use itch.io's embed-upload wrapper unchanged to preserve publisher attribution and origin checks.
- Mirror the root game manifest at `public/calc/games-manifest.json` when appending games so the preview and GitHub Pages serve the same library entries.
