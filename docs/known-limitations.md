# Known Limitations

- Header-based auth is for local development and controlled demos only.
- The default search provider is local metadata generation, not live web search.
- Citation verification checks source linkage, not global truth.
- PDF layout is functional and professional, but not yet a branded report designer.
- Worker queue plumbing is prepared, but the default pipeline endpoint still runs sequentially.
- Exports are stored on the local/container filesystem. Production should use persistent disk or object storage.
- The frontend is optimized for the core single-user workflow, not team collaboration.
- The app supports English-language HTML and PDF sources first.
- There is no billing, organization management, or audit log yet.
