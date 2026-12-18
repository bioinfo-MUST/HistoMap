import os
import json
import struct
import zlib
import numpy as np
from PIL import Image
import argparse

def extract_and_stitch_cloupe_image(cloupe_filepath, output_dir, zoom_level=None, output_format="tiff", verbose=True):
    """
    Extract image tiles from a Cloupe file and stitch them into a complete image.
    
    Args:
        cloupe_filepath: Path to the Cloupe file
        output_dir: Directory to save extracted tiles and final image
        zoom_level: Zoom level to extract (if None, will auto-detect highest zoom level)
        output_format: Output format for the stitched image ("tiff" or "png")
        verbose: Whether to print progress information
    """
    # Create output directories
    os.makedirs(output_dir, exist_ok=True)
    
    if verbose:
        print(f"Processing {cloupe_filepath}...")
    
    # Read the Cloupe file
    with open(cloupe_filepath, 'rb') as f:
        data = f.read()
    
    # Parse the header to get metadata
    if verbose:
        print("Parsing file header...")
    
    try:
        # Try to parse the JSON header
        header_size = 4096  # Default header size
        header_data = data[:1024].split(b'\x00')[0]  # Read first 1024 bytes and split at first null byte
        
        try:
            header = json.loads(header_data.decode('utf-8'))
            if 'headerSize' in header:
                header_size = header['headerSize']
            if 'indexBlock' in header:
                index_block = header['indexBlock']
                index_block_start = index_block.get('Start')
                index_block_end = index_block.get('End')
                index_block_compression = index_block.get('CompressionType')
            else:
                index_block_start = None
                index_block_end = None
                index_block_compression = None
                
            if verbose:
                print(f"Found header: size={header_size}, index_block={index_block_start}-{index_block_end}")
                
        except Exception as e:
            if verbose:
                print(f"Could not parse JSON header: {e}")
            index_block_start = None
            index_block_end = None
            index_block_compression = None
            
        # If we couldn't get the index block location from the header,
        # try to find it using pattern matching or metadata
        if index_block_start is None or index_block_end is None:
            if verbose:
                print("Index block not found in header, looking for JSON patterns...")
            
            # Try to find JSON start/end markers
            # This is a simplistic approach, but might work in some cases
            json_starts = [i for i in range(len(data)) if data[i:i+2] == b'{"']
            if json_starts:
                for start in json_starts:
                    try:
                        # Try to read a JSON object from this position
                        # Read a reasonable chunk and try to parse it
                        chunk = data[start:start+1000000]  # Read 1MB chunk
                        # Find the end of the JSON object (closing brace)
                        depth = 0
                        for i, c in enumerate(chunk):
                            if c == ord('{'):
                                depth += 1
                            elif c == ord('}'):
                                depth -= 1
                                if depth == 0:
                                    # Found the end of the JSON object
                                    end = start + i + 1
                                    json_data = data[start:end]
                                    try:
                                        metadata = json.loads(json_data.decode('utf-8'))
                                        if 'SpatialImageTiles' in metadata:
                                            if verbose:
                                                print(f"Found metadata JSON at offset {start}-{end}")
                                            break
                                    except:
                                        pass
                    except Exception as e:
                        if verbose:
                            print(f"Error while searching for JSON: {e}")
            
        # If we have index block location, try to extract and parse it
        if index_block_start is not None and index_block_end is not None:
            if verbose:
                print(f"Extracting index block from offsets {index_block_start}-{index_block_end}...")
            
            index_block_data = data[index_block_start:index_block_end]
            
            # Try to decompress if needed
            if index_block_compression == 1:  # Assume 1 means zlib compression
                try:
                    # Try different window bits for zlib decompression
                    for window_bits in [15, -15, 31, -31]:
                        try:
                            decompressed_data = zlib.decompress(index_block_data, window_bits)
                            if verbose:
                                print(f"Successfully decompressed index block with window_bits={window_bits}")
                            metadata_str = decompressed_data.decode('utf-8')
                            metadata = json.loads(metadata_str)
                            break
                        except Exception as e:
                            if verbose:
                                print(f"Failed to decompress with window_bits={window_bits}: {e}")
                except Exception as e:
                    if verbose:
                        print(f"Could not decompress index block: {e}")
                    metadata = None
            else:
                # Not compressed
                try:
                    metadata_str = index_block_data.decode('utf-8')
                    metadata = json.loads(metadata_str)
                except Exception as e:
                    if verbose:
                        print(f"Could not parse index block as JSON: {e}")
                    metadata = None
        else:
            metadata = None
        
        # If we still don't have the metadata, use the provided index_block.bin file as a fallback
        if metadata is None:
            if verbose:
                print("Could not extract metadata from Cloupe file, using provided index_block.bin")
            try:
                with open('index_block.bin', 'r') as f:
                    metadata = json.load(f)
            except Exception as e:
                print(f"Error loading index_block.bin: {e}")
                return None
        
        # Save the extracted metadata for debugging
        metadata_path = os.path.join(output_dir, 'extracted_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        if verbose:
            print(f"Metadata saved to {metadata_path}")
        
        # Find the SpatialImageTiles section
        spatial_image_tiles = None
        for section in metadata.get('SpatialImageTiles', []):
            if 'Tiles' in section:
                spatial_image_tiles = section
                break
        
        if not spatial_image_tiles:
            print("Error: Could not find SpatialImageTiles section in metadata")
            return None
        
        # Get image dimensions
        image_dims = spatial_image_tiles.get('Dims', [0, 0])
        image_width, image_height = image_dims
        
        if verbose:
            print(f"Image dimensions: {image_width} x {image_height}")
        
        # Get tile information
        tile_size = spatial_image_tiles.get('TileSize', 512)
        tile_overlap = spatial_image_tiles.get('TileOverlap', 0)
        
        if verbose:
            print(f"Tile size: {tile_size}, Tile overlap: {tile_overlap}")
        
        # Auto-detect available zoom levels by analyzing tile paths
        zoom_levels = set()
        for tile_path in spatial_image_tiles['Tiles'].keys():
            try:
                level = int(tile_path.split('/')[0])
                zoom_levels.add(level)
            except (ValueError, IndexError):
                continue
        
        # If no zoom level was specified, use the highest available
        if zoom_level is None:
            if zoom_levels:
                zoom_level = max(zoom_levels)
                if verbose:
                    print(f"Auto-detected highest zoom level: {zoom_level}")
            else:
                zoom_level = 14  # Fallback to default
                if verbose:
                    print(f"Could not detect zoom levels, using default: {zoom_level}")
        elif zoom_level not in zoom_levels and zoom_levels:
            # If specified zoom level doesn't exist, use the highest available
            original_zoom = zoom_level
            zoom_level = max(zoom_levels)
            if verbose:
                print(f"Specified zoom level {original_zoom} not found, using highest available: {zoom_level}")
        
        # Get all tiles for the specified zoom level
        tiles = {}
        for tile_path, tile_info in spatial_image_tiles['Tiles'].items():
            if tile_path.startswith(f"{zoom_level}/"):
                tiles[tile_path] = tile_info
        
        if verbose:
            print(f"Found {len(tiles)} tiles for zoom level {zoom_level}")
        
        if not tiles:
            print(f"Error: No tiles found for zoom level {zoom_level}")
            return None
        
        # Create tiles directory for this zoom level
        tiles_dir = os.path.join(output_dir, f'tiles_zoom_{zoom_level}')
        os.makedirs(tiles_dir, exist_ok=True)
        
        # Extract and save tiles
        if verbose:
            print("Extracting tiles...")
        
        for i, (tile_path, tile_info) in enumerate(tiles.items()):
            if verbose and i % 20 == 0:
                print(f"Extracting tile {i+1}/{len(tiles)}...")
            
            # Get tile coordinates
            parts = tile_path.split('/')
            level = int(parts[0])
            coords = parts[1].split('.')[0]
            x, y = map(int, coords.split('_'))
            
            # Get tile data offsets
            start_offset = tile_info['Start']
            end_offset = tile_info['End']
            
            # Extract tile data
            tile_data = data[start_offset:end_offset]
            
            # Save tile
            tile_output_path = os.path.join(tiles_dir, f"{x}_{y}.png")
            with open(tile_output_path, 'wb') as out:
                out.write(tile_data)
        
        # Find max x and y coordinates to determine the grid size
        max_x = max_y = 0
        for tile_path in tiles.keys():
            parts = tile_path.split('/')[1].split('.')[0]
            x, y = map(int, parts.split('_'))
            max_x = max(max_x, x)
            max_y = max(max_y, y)
        
        if verbose:
            print(f"Tile grid size: {max_x+1} x {max_y+1}")
        
        # Get the first tile to determine the actual tile size
        sample_tile_path = list(tiles.keys())[0]
        parts = sample_tile_path.split('/')[1].split('.')[0]
        x, y = map(int, parts.split('_'))
        sample_tile = Image.open(os.path.join(tiles_dir, f"{x}_{y}.png"))
        actual_tile_size = sample_tile.size
        
        if verbose:
            print(f"Actual tile size: {actual_tile_size}")
        
        # Calculate the effective tile size accounting for overlap
        effective_tile_width = actual_tile_size[0] - tile_overlap
        effective_tile_height = actual_tile_size[1] - tile_overlap
        
        # Create a blank canvas for the output image
        # For highest zoom level, use the full image dimensions
        # For lower zoom levels, scale accordingly
        if zoom_level == max(zoom_levels):  # If using the highest zoom level
            output_width = image_width
            output_height = image_height
        else:
            scale_factor = 2 ** (max(zoom_levels) - zoom_level)
            output_width = image_width // scale_factor
            output_height = image_height // scale_factor
        
        if verbose:
            print(f"Creating output image with dimensions: {output_width} x {output_height}")
        
        # Initialize the output image
        output_image = Image.new('RGB', (output_width, output_height), (255, 255, 255))
        
        # Stitch the tiles together
        if verbose:
            print("Stitching tiles...")
        
        for tile_path in sorted(tiles.keys()):
            parts = tile_path.split('/')[1].split('.')[0]
            x, y = map(int, parts.split('_'))
            
            tile_img_path = os.path.join(tiles_dir, f"{x}_{y}.png")
            if os.path.exists(tile_img_path):
                tile_img = Image.open(tile_img_path)
                
                # Calculate position accounting for overlap
                pos_x = x * effective_tile_width
                pos_y = y * effective_tile_height
                
                # Paste the tile into the output image
                output_image.paste(tile_img, (pos_x, pos_y))
            else:
                if verbose:
                    print(f"Warning: Tile {tile_path} not found")
        
        # Save the stitched image in the requested format
        if output_format.lower() == "tiff":
            output_image_path = os.path.join(output_dir, f"stitched_image_zoom_{zoom_level}.tiff")
            # Save as TIFF with additional metadata and compression
            output_image.save(output_image_path, format="TIFF", 
                             compression="tiff_deflate",  # Use deflate compression for better quality
                             resolution_unit="inch",
                             resolution=300,  # 300 DPI
                             dpi=(300, 300))
        else:
            output_image_path = os.path.join(output_dir, f"stitched_image_zoom_{zoom_level}.png")
            output_image.save(output_image_path, format="PNG")
        
        if verbose:
            print(f"Stitched image saved to {output_image_path}")
            if len(zoom_levels) > 1:
                print(f"Available zoom levels were: {sorted(zoom_levels)}")
        
        return output_image_path
        
    except Exception as e:
        print(f"Error: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description='Extract and stitch images from a Cloupe file')
    parser.add_argument('cloupe_file', help='Path to the Cloupe file')
    parser.add_argument('--output', '-o', default='output', help='Output directory')
    parser.add_argument('--zoom', '-z', type=int, help='Zoom level to extract (if not specified, uses highest available)')
    parser.add_argument('--format', '-f', choices=['tiff', 'png'], default='tiff', help='Output format (tiff or png)')
    parser.add_argument('--quiet', '-q', action='store_true', help='Suppress verbose output')
    
    args = parser.parse_args()
    
    extract_and_stitch_cloupe_image(
        args.cloupe_file,
        args.output,
        args.zoom,
        args.format,
        not args.quiet
    )

if __name__ == "__main__":
    main()
