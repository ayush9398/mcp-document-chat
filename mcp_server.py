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

    docs[doc_id] = docs[doc_id].replace(old_str, new_str)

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

# TODO: Write a prompt to rewrite a doc in markdown format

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
# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
