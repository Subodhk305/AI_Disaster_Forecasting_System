import React, { useEffect, useRef } from 'react'
import mapboxgl from 'mapbox-gl'
import 'mapbox-gl/dist/mapbox-gl.css'

function MapView() {
  const mapContainer = useRef(null)
  
  useEffect(() => {
    mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_TOKEN || 'your-token'
    
    const map = new mapboxgl.Map({
      container: mapContainer.current,
      style: 'mapbox://styles/mapbox/dark-v11',
      center: [0, 20],
      zoom: 2
    })
    
    // Add sample markers
    new mapboxgl.Marker({ color: '#ff5252' })
      .setLngLat([139.6917, 35.6895])
      .setPopup(new mapboxgl.Popup().setHTML('<h3>Earthquake</h3><p>Probability: 0.85</p>'))
      .addTo(map)
    
    return () => map.remove()
  }, [])
  
  return <div ref={mapContainer} style={{ width: '100%', height: '100%' }} />
}

export default MapView