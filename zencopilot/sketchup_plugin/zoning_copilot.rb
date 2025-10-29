# Zoning Envelope Copilot for SketchUp
# Author: Mohamed Darwiche
# Version: 1.0.0
# 
# This plugin imports zoning envelope geometry from the Zoning Copilot API
# into SketchUp for architectural design and massing studies.

require 'sketchup.rb'
require 'extensions.rb'

module ZoningCopilot
  VERSION = '1.0.0'
  
  # Create the extension
  extension = SketchupExtension.new('Zoning Copilot', 'zoning_copilot/main.rb')
  extension.description = 'Import zoning envelopes from Detroit parcel data directly into SketchUp. Generate buildable area geometry based on setbacks, FAR, and height limits.'
  extension.version = VERSION
  extension.creator = 'Zoning Copilot'
  extension.copyright = '2025, Zoning Copilot'
  
  # Register the extension
  Sketchup.register_extension(extension, true)
end

