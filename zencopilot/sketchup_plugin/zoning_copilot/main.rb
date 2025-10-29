# Zoning Copilot - Main Implementation
# This file contains the core functionality for importing zoning envelopes

require 'sketchup.rb'
require 'net/http'
require 'json'
require 'uri'

module ZoningCopilot
  
  # Configuration
  API_URL = 'http://localhost:8000'
  
  # Add menu items
  unless file_loaded?(__FILE__)
    # Add to Plugins menu
    plugins_menu = UI.menu('Plugins')
    zoning_menu = plugins_menu.add_submenu('Zoning Copilot')
    
    zoning_menu.add_item('Import Zoning Envelope...') {
      self.import_envelope_dialog
    }
    
    zoning_menu.add_item('Settings...') {
      self.show_settings
    }
    
    zoning_menu.add_separator
    
    zoning_menu.add_item('About') {
      self.show_about
    }
    
    file_loaded(__FILE__)
  end
  
  # Show dialog to get parcel ID from user
  def self.import_envelope_dialog
    # Get parcel ID from user
    prompts = ['Parcel ID:']
    defaults = ['02000184.']
    input = UI.inputbox(prompts, defaults, 'Import Zoning Envelope')
    
    return unless input
    
    parcel_id = input[0].strip
    
    if parcel_id.empty?
      UI.messagebox('Please enter a parcel ID')
      return
    end
    
    # Show progress
    Sketchup.status_text = "Fetching envelope for #{parcel_id}..."
    
    # Fetch envelope from API
    begin
      envelope_data = fetch_envelope(parcel_id)
      
      if envelope_data
        # Import into SketchUp
        import_envelope_geometry(envelope_data)
        UI.messagebox("Successfully imported envelope for:\n#{envelope_data['address']}", MB_OK)
      else
        UI.messagebox('Failed to fetch envelope data. Make sure the API is running on localhost:8000', MB_ERROR)
      end
      
    rescue => e
      UI.messagebox("Error: #{e.message}\n\nMake sure the Zoning Copilot API is running on localhost:8000", MB_ERROR)
    ensure
      Sketchup.status_text = ""
    end
  end
  
  # Fetch envelope data from API
  def self.fetch_envelope(parcel_id)
    uri = URI("#{API_URL}/envelope/calculate")
    
    http = Net::HTTP.new(uri.host, uri.port)
    http.read_timeout = 30
    
    request = Net::HTTP::Post.new(uri.path, {'Content-Type' => 'application/json'})
    request.body = {parcel_id: parcel_id}.to_json
    
    response = http.request(request)
    
    if response.code == '200'
      JSON.parse(response.body)
    else
      nil
    end
  rescue => e
    puts "API Error: #{e.message}"
    nil
  end
  
  # Import envelope geometry into SketchUp
  def self.import_envelope_geometry(data)
    model = Sketchup.active_model
    
    # Start operation (for undo)
    model.start_operation('Import Zoning Envelope', true)
    
    begin
      # Create a group for the envelope
      envelope_group = model.active_entities.add_group
      entities = envelope_group.entities
      
      # Get geometry data
      geom = data['envelope_geometry']
      
      if geom.nil? || geom['coordinates'].nil?
        UI.messagebox("No buildable area for this parcel.\n\nSetbacks may consume the entire lot.", MB_EXCLAMATION)
        model.abort_operation
        return
      end
      
      # Extract coordinates (GeoJSON format: [x, y] pairs)
      coords = geom['coordinates'][0]  # Exterior ring
      
      if coords.length < 3
        UI.messagebox("Invalid geometry data", MB_ERROR)
        model.abort_operation
        return
      end
      
      # Convert to SketchUp points
      # Note: We'll scale down from feet and convert coordinate system
      # GeoJSON uses State Plane coordinates, we'll center at origin
      
      # Find center point for translation
      min_x = coords.map { |pt| pt[0] }.min
      max_x = coords.map { |pt| pt[0] }.max
      min_y = coords.map { |pt| pt[1] }.min
      max_y = coords.map { |pt| pt[1] }.max
      
      center_x = (min_x + max_x) / 2.0
      center_y = (min_y + max_y) / 2.0
      
      # Create points array (translate to origin, convert to inches)
      # SketchUp internal units are inches
      points = []
      coords[0...-1].each do |coord|  # Skip last point (same as first)
        x = (coord[0] - center_x) * 12.0  # feet to inches
        y = (coord[1] - center_y) * 12.0
        points << Geom::Point3d.new(x, y, 0)
      end
      
      # Create face from points
      face = entities.add_face(points)
      
      if face
        # Extrude to max height
        max_height = data['metrics']['max_height_ft'] || 35.0
        height_inches = max_height * 12.0
        
        face.pushpull(height_inches)
        
        # Add color based on zoning type
        material = model.materials.add("Zoning_#{data['zoning_code']}")
        
        # Different colors for different zoning types
        case data['zoning_code']
        when /^[1-2]\d{2}$/  # Residential (100-200 series)
          material.color = Sketchup::Color.new(100, 150, 255, 128)  # Light blue
        when /^3\d{2}$/  # Commercial (300 series)
          material.color = Sketchup::Color.new(255, 150, 100, 128)  # Orange
        when /^4\d{2}$/  # High-rise (400 series)
          material.color = Sketchup::Color.new(200, 100, 255, 128)  # Purple
        else
          material.color = Sketchup::Color.new(150, 150, 150, 128)  # Gray
        end
        
        # Apply material to all faces
        entities.each { |e| e.material = material if e.is_a?(Sketchup::Face) }
        
        # Add attributes
        envelope_group.set_attribute('ZoningCopilot', 'parcel_id', data['parcel_id'])
        envelope_group.set_attribute('ZoningCopilot', 'address', data['address'])
        envelope_group.set_attribute('ZoningCopilot', 'zoning_code', data['zoning_code'])
        envelope_group.set_attribute('ZoningCopilot', 'zoning_name', data['zoning_name'])
        envelope_group.set_attribute('ZoningCopilot', 'lot_size_sqft', data['metrics']['parcel_area_sqft'])
        envelope_group.set_attribute('ZoningCopilot', 'buildable_area_sqft', data['metrics']['buildable_area_sqft'])
        envelope_group.set_attribute('ZoningCopilot', 'max_height_ft', data['metrics']['max_height_ft'])
        envelope_group.set_attribute('ZoningCopilot', 'max_stories', data['metrics']['max_stories'])
        envelope_group.set_attribute('ZoningCopilot', 'achievable_stories', data['metrics']['achievable_stories'])
        
        # Name the group
        envelope_group.name = "Envelope - #{data['address']}"
        
        # Zoom to show
        model.active_view.zoom(envelope_group)
      else
        UI.messagebox("Failed to create geometry", MB_ERROR)
      end
      
      model.commit_operation
      
    rescue => e
      model.abort_operation
      raise e
    end
  end
  
  # Show settings dialog
  def self.show_settings
    current_url = Sketchup.read_default('ZoningCopilot', 'api_url', API_URL)
    
    prompts = ['API URL:']
    defaults = [current_url]
    input = UI.inputbox(prompts, defaults, 'Zoning Copilot Settings')
    
    if input
      Sketchup.write_default('ZoningCopilot', 'api_url', input[0])
      UI.messagebox('Settings saved')
    end
  end
  
  # Show about dialog
  def self.show_about
    msg = "Zoning Envelope Copilot v#{VERSION}\n\n"
    msg += "Import zoning envelopes from Detroit parcel data\n"
    msg += "directly into SketchUp for architectural design.\n\n"
    msg += "Features:\n"
    msg += "• Real Detroit parcel data (400+ properties)\n"
    msg += "• Automatic setback calculations\n"
    msg += "• FAR and height limit enforcement\n"
    msg += "• 3D buildable envelope geometry\n\n"
    msg += "API: #{API_URL}\n\n"
    msg += "© 2025 Zoning Copilot"
    
    UI.messagebox(msg, MB_OK)
  end
  
end

