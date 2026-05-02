import io
import html
import re
import zipfile
from pathlib import Path

from app.repositories.knowledge_novel_repo import KnowledgeNovelRepository


SUPPORTED_KNOWLEDGE_EXTENSIONS = {".txt", ".md", ".markdown", ".mobi", ".epub", ".html", ".htm"}


class KnowledgeLibraryService:
    def __init__(self, repo: KnowledgeNovelRepository):
        self.repo = repo

    def scan_path(self, raw_path: str) -> list[dict]:
        path = Path(raw_path).expanduser().resolve()
        if not path.exists():
            raise FileNotFoundError(f"Path not found: {path}")

        files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
        candidates = []
        for file_path in files:
            if file_path.suffix.lower() not in SUPPORTED_KNOWLEDGE_EXTENSIONS:
                continue
            stat = file_path.stat()
            candidates.append(
                {
                    "name": file_path.name,
                    "path": str(file_path),
                    "file_type": file_path.suffix.lower().lstrip("."),
                    "size_bytes": stat.st_size,
                }
            )
        return candidates

    def import_file(self, raw_path: str):
        path = Path(raw_path).expanduser().resolve()
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"File not found: {path}")
        if path.suffix.lower() not in SUPPORTED_KNOWLEDGE_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {path.suffix}")

        content = self._extract_content(path)
        synopsis = self._build_synopsis(content, path)
        title = path.stem
        source = str(path)
        record = self.repo.upsert_by_source(
            source=source,
            title=title,
            author="文件导入",
            genre=path.suffix.lower().lstrip(".") or "text",
            synopsis=synopsis,
            content=content,
            tags_json=[f"ext:{path.suffix.lower().lstrip('.')}"],
        )
        return record

    def import_uploaded_file(self, file_name: str, content_bytes: bytes, source_name: str | None = None):
        suffix = Path(file_name).suffix.lower()
        if suffix not in SUPPORTED_KNOWLEDGE_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {suffix}")

        content = self._extract_content_from_bytes(file_name, content_bytes)
        source = source_name or f"upload:{file_name}"
        return self.repo.upsert_by_source(
            source=source,
            title=Path(file_name).stem,
            author="上传导入",
            genre=suffix.lstrip(".") or "text",
            synopsis=self._build_synopsis(content, Path(file_name)),
            content=content,
            tags_json=[f"ext:{suffix.lstrip('.')}"],
        )

    def import_uploaded_files(self, files: list[tuple[str, bytes]]) -> dict:
        imported = []
        skipped_count = 0
        for file_name, content_bytes in files:
            suffix = Path(file_name).suffix.lower()
            if suffix not in SUPPORTED_KNOWLEDGE_EXTENSIONS:
                skipped_count += 1
                continue
            imported.append(self.import_uploaded_file(file_name, content_bytes))
        return {"imported_count": len(imported), "skipped_count": skipped_count, "records": imported}

    def import_folder(self, raw_path: str) -> dict:
        candidates = self.scan_path(raw_path)
        imported = []
        for candidate in candidates:
            imported.append(self.import_file(candidate["path"]))
        return {
            "imported_count": len(imported),
            "skipped_count": 0,
            "records": imported,
        }

    def _build_synopsis(self, content: str, path: Path) -> str:
        preview = re.sub(r"\s+", " ", content).strip()[:160]
        prefix = f"来源文件: {path.name}"
        return prefix if not preview else f"{prefix} | 摘要: {preview}"

    def _extract_content(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix in {".txt", ".md", ".markdown"}:
            return self._read_text_file(path)
        if suffix in {".html", ".htm"}:
            return self._strip_html(self._read_text_file(path))
        if suffix == ".epub":
            return self._read_epub(path)
        if suffix == ".mobi":
            return self._read_mobi(path)
        return self._read_text_file(path)

    def _extract_content_from_bytes(self, file_name: str, content_bytes: bytes) -> str:
        suffix = Path(file_name).suffix.lower()
        if suffix in {".txt", ".md", ".markdown"}:
            return self._decode_text_bytes(content_bytes)
        if suffix in {".html", ".htm"}:
            return self._strip_html(self._decode_text_bytes(content_bytes))
        if suffix == ".epub":
            return self._read_epub_bytes(content_bytes)
        if suffix == ".mobi":
            return self._read_mobi_bytes(content_bytes)
        return self._decode_text_bytes(content_bytes)

    def _read_text_file(self, path: Path) -> str:
        return self._decode_text_bytes(path.read_bytes())

    def _decode_text_bytes(self, data: bytes) -> str:
        for encoding in ("utf-8", "utf-8-sig", "gb18030", "gbk", "big5"):
            try:
                return data.decode(encoding)
            except UnicodeDecodeError:
                continue
        return data.decode("utf-8", errors="ignore")

    def _strip_html(self, raw_html: str) -> str:
        text = re.sub(r"<script.*?</script>", "", raw_html, flags=re.S | re.I)
        text = re.sub(r"<style.*?</style>", "", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        return html.unescape(re.sub(r"\s+", " ", text)).strip()

    def _read_epub(self, path: Path) -> str:
        fragments: list[str] = []
        with zipfile.ZipFile(path, "r") as archive:
            for name in archive.namelist():
                lowered = name.lower()
                if not lowered.endswith((".html", ".xhtml", ".htm")):
                    continue
                fragments.append(self._strip_html(archive.read(name).decode("utf-8", errors="ignore")))
        return "\n\n".join(fragment for fragment in fragments if fragment).strip()

    def _read_epub_bytes(self, data: bytes) -> str:
        fragments: list[str] = []
        with zipfile.ZipFile(io.BytesIO(data), "r") as archive:
            for name in archive.namelist():
                lowered = name.lower()
                if not lowered.endswith((".html", ".xhtml", ".htm")):
                    continue
                fragments.append(self._strip_html(archive.read(name).decode("utf-8", errors="ignore")))
        return "\n\n".join(fragment for fragment in fragments if fragment).strip()

    def _read_mobi(self, path: Path) -> str:
        data = path.read_bytes()
        return self._read_mobi_bytes(data)

    def _read_mobi_bytes(self, data: bytes) -> str:
        decoded = data.decode("utf-8", errors="ignore")
        cleaned = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\u4e00-\u9fff]", "", decoded)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if len(cleaned) >= 80:
            return cleaned

        chunks = re.findall(rb"[\x20-\x7E\x80-\xFF]{20,}", data)
        merged = "\n".join(chunk.decode("utf-8", errors="ignore") for chunk in chunks)
        return re.sub(r"\s+", " ", merged).strip()
