import uuid

import chromadb


class Portfolio:
    """Holds the candidate's projects in a vector DB and finds the ones
    most relevant to a job."""

    def __init__(self):
        # In-memory client: each run starts fresh with the current resume.
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection(name="portfolio")

    def load_projects(self, projects):
        for project in projects:
            tech = ", ".join(project.get("tech", []))
            title = project.get("title", "")
            if not (tech or title):
                continue
            self.collection.add(
                documents=f"{title}. {tech}",
                metadatas={"title": title, "link": project.get("link") or ""},
                ids=[str(uuid.uuid4())],
            )

    def find_projects(self, skills, n_results=2):
        if self.collection.count() == 0:
            return []
        query = ", ".join(skills) if isinstance(skills, list) else str(skills)
        n = min(n_results, self.collection.count())
        results = self.collection.query(query_texts=[query], n_results=n)
        found = []
        for meta in results["metadatas"][0]:
            line = meta["title"]
            if meta["link"]:
                line += f" ({meta['link']})"
            found.append(line)
        return found