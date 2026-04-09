from mcp.server.fastmcp import FastMCP 

mcp=FastMCP("Math")

@mcp.tool()
def add(a:int,b:int)->int:
    """Add two Numbers"""
    return a+b

@mcp.tool()
def multtiply(a:int,b:int):
    """Mutiply two Numbers"""
    return a*b

if __name__=="__main__":
    mcp.run(transport="studio")
