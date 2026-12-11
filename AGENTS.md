# Agent instructions

- This is a new Typst-native thesis environment, not a line-by-line LaTeX port.
- Preserve separation of content, metadata, styles, scientific notation, bibliography, and tools.
- Keep the guide buildable independently of the student manuscript. Do not require Docker or paid services.
- Use the pinned CLI via tools/project.py. Never silently substitute system fonts, change compiler versions, or fabricate a successful build.
- Use only synthetic/public example content. Do not copy private research manuscripts or personal metadata from the old template.
- Do not edit automatically exported bibliography entries as a routine workflow.
- Changes should have a reproducible test; report CI status, warnings, and unverified GUI/physical submission requirements.
- Keep generated PDFs and downloaded tooling out of Git. Document intentional design changes and unresolved limitations.

- Developer CI runs only in the canonical repository. Student copies must not automatically run sample-specific regression tests or upload their manuscripts. Keep release candidates separate from published releases.
