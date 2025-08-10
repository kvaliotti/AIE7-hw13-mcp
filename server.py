from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os
from dice_roller import DiceRoller
from findicon import IconFinder

load_dotenv()

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))
client_icon = os.getenv("ICONFINDER_API_KEY")

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

@mcp.tool()
def find_icon(query: str, count: int = 10) -> object:
    """Find an icon for the given query"""
    icon_finder = IconFinder(query, count, client_icon)
    return icon_finder.find_icon()

@mcp.tool()
def download_icons(query: str, count: int = 10, size: int = 64) -> dict:
    """Download icons for the given query to local directory"""
    icon_finder = IconFinder(query, count, client_icon)
    downloaded_files = icon_finder.download_icons(preferred_size=size)
    
    return {
        "query": query,
        "downloaded_count": len(downloaded_files),
        "download_directory": str(icon_finder.download_dir),
        "files": downloaded_files
    }

@mcp.tool()
def show_icon_info(query: str, count: int = 10) -> str:
    """Show detailed information about found icons"""
    icon_finder = IconFinder(query, count, client_icon)
    search_results = icon_finder.find_icon()
    
    if "error" in search_results:
        return f"Error: {search_results['error']}"
    
    icons = search_results.get("icons", [])
    total = search_results.get("total_count", 0)
    
    info = f"Found {len(icons)} icons (out of {total} total) for '{query}':\n\n"
    
    for i, icon in enumerate(icons, 1):
        icon_id = icon.get("icon_id", "Unknown")
        tags = ", ".join(icon.get("tags", []))
        is_premium = icon.get("is_premium", False)
        icon_type = icon.get("type", "Unknown")
        
        info += f"{i}. Icon ID: {icon_id}\n"
        info += f"   Tags: {tags}\n"
        info += f"   Type: {icon_type} {'(Premium)' if is_premium else '(Free)'}\n"
        
        # Show available sizes
        raster_sizes = icon.get("raster_sizes", [])
        if raster_sizes:
            sizes = [str(size.get("size", "?")) for size in raster_sizes[:5]]
            info += f"   Sizes: {', '.join(sizes)}px{'...' if len(raster_sizes) > 5 else ''}\n"
        
        info += "\n"
    
    return info

if __name__ == "__main__":
    mcp.run(transport="stdio")