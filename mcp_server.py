from pydantic import Field
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

@mcp.tool(
    name  = "read_doc_tool",
    description = "Read contents of a document and return as string"
)
def read_doc(
    doc_id:str = Field(description = "Id of doc to read")
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")

    return docs[doc_id]

@mcp.tool(
    name= "edit_doc",
    description = "Edit a document"
)
def edit_doc(
    doc_id: str = Field(description= "Id of the document to edit"),
    old_str: str = Field(description = "old string to find"),
    new_str: str = Field(description = "new string to replace with")
): 
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")

    if old_str not in docs[doc_id]:
        raise ValueError(f"Text to replace not found in {doc_id}")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)
    return docs[doc_id]

@mcp.resource(
    "docs://documents",
    mime_type="application/json"
)
def list_docs() -> list[str]:
    return list(docs.keys())

@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"
)
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Requested document with doc id {doc_id} not found")
    return docs[doc_id]

@mcp.prompt(
    name="format",
    description="Rewrites document into markdown format"
)
def format(doc_id:str = Field(description="Id of document to format")) -> list[base.Message]:
    prompt = f""" Read the contents of the document and format it into markdown format.
    The id of  the document to format is
    <document>
    {doc_id}
    </document>
    """
    return [base.UserMessage(prompt)]


@mcp.prompt(
    name="summarize",
    description="Summarizes a document in a few bullet points"
)
def summarize(doc_id: str = Field(description="Id of document to summarize")) -> list[base.Message]:
    prompt = f"""Read the document with the id below using the read_doc_tool tool, then summarize it
    in at most five short bullet points. Use only what the document says.
    <document>
    {doc_id}
    </document>
    """
    return [base.UserMessage(prompt)]


if __name__ == "__main__":
    mcp.run(transport="stdio")
