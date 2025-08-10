import requests
import os
from pathlib import Path


class IconFinder:
    def __init__(self, query, count=10, token=os.getenv("ICONFINDER_API_KEY")):
        self.query = query
        self.count = count
        self.token = token
        self.download_dir = Path("downloaded_icons")
        self.download_dir.mkdir(exist_ok=True)

    def find_icon(self):
        """Find icons and return results with download info"""
        try:
            url = f"https://api.iconfinder.com/v4/icons/search?query={self.query}&count={self.count}"
            headers = {
                "accept": "application/json",
                "Authorization": f"Bearer {self.token}"
            }
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            
            # Add download info to response
            data['download_info'] = f"Found {len(data.get('icons', []))} icons for '{self.query}'"
            
            return data
            
        except requests.exceptions.RequestException as e:
            return {"error": f"Failed to fetch icons: {str(e)}", "icons": []}
        except Exception as e:
            return {"error": f"Unexpected error: {str(e)}", "icons": []}

    def download_icons(self, preferred_size=64):
        """Download all found icons to local directory"""
        search_results = self.find_icon()
        
        if "error" in search_results:
            print(f"Error: {search_results['error']}")
            return []
        
        icons = search_results.get("icons", [])
        downloaded_files = []
        
        print(f"Downloading {len(icons)} icons for '{self.query}'...")
        
        for i, icon in enumerate(icons, 1):
            try:
                # Find the best size to download
                download_url = self._get_best_download_url(icon, preferred_size)
                
                if download_url:
                    # Create filename
                    icon_id = icon.get("icon_id", f"icon_{i}")
                    file_extension = "png"  # Default to PNG
                    filename = f"{self.query}_{icon_id}_{preferred_size}px.{file_extension}"
                    filepath = self.download_dir / filename
                    
                    # Download the file
                    print(f"Downloading {i}/{len(icons)}: {filename}")
                    response = requests.get(download_url, stream=True)
                    response.raise_for_status()
                    
                    with open(filepath, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    downloaded_files.append({
                        "filename": filename,
                        "path": str(filepath),
                        "icon_id": icon_id,
                        "size": preferred_size
                    })
                    
            except Exception as e:
                print(f"Failed to download icon {i}: {str(e)}")
        
        print(f"\nDownloaded {len(downloaded_files)} icons to: {self.download_dir}")
        return downloaded_files

    def _get_best_download_url(self, icon, preferred_size):
        """Get the best download URL for the preferred size"""
        raster_sizes = icon.get("raster_sizes", [])
        
        # Try to find exact size match
        for size_info in raster_sizes:
            if size_info.get("size") == preferred_size:
                formats = size_info.get("formats", [])
                if formats and formats[0].get("download_url"):
                    return formats[0]["download_url"]
        
        # Fallback: use preview URL from closest size
        for size_info in raster_sizes:
            formats = size_info.get("formats", [])
            if formats and formats[0].get("preview_url"):
                return formats[0]["preview_url"]
        
        return None

    def show_icons(self):
        """Display information about found icons"""
        search_results = self.find_icon()
        
        if "error" in search_results:
            print(f"Error: {search_results['error']}")
            return
        
        icons = search_results.get("icons", [])
        total = search_results.get("total_count", 0)
        
        print(f"\n=== Found {len(icons)} icons (out of {total} total) for '{self.query}' ===\n")
        
        for i, icon in enumerate(icons, 1):
            icon_id = icon.get("icon_id", "Unknown")
            tags = ", ".join(icon.get("tags", []))
            is_premium = icon.get("is_premium", False)
            icon_type = icon.get("type", "Unknown")
            
            print(f"{i}. Icon ID: {icon_id}")
            print(f"   Tags: {tags}")
            print(f"   Type: {icon_type} {'(Premium)' if is_premium else '(Free)'}")
            
            # Show available sizes
            raster_sizes = icon.get("raster_sizes", [])
            if raster_sizes:
                sizes = [str(size.get("size", "?")) for size in raster_sizes[:5]]  # Show first 5 sizes
                print(f"   Sizes: {', '.join(sizes)}px{'...' if len(raster_sizes) > 5 else ''}")
            
            print()

if __name__ == "__main__":
    query = input("Enter query: ")
    count = int(input("How many icons? (default 10): ") or 10)
    
    icon_finder = IconFinder(query, count)
    
    # Show icons info
    icon_finder.show_icons()
    
    # Ask if user wants to download
    download = input("\nDownload icons? (y/N): ").lower().strip()
    if download in ['y', 'yes']:
        size = int(input("Preferred size in pixels (default 64): ") or 64)
        downloaded = icon_finder.download_icons(size)
        
        if downloaded:
            print(f"\nDownloaded files:")
            for file_info in downloaded:
                print(f"  - {file_info['filename']}") 