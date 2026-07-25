import 'package:flutter/material.dart';

class CctvSimulationPage extends StatefulWidget {
  const CctvSimulationPage({super.key});

  @override
  State<CctvSimulationPage> createState() => _CctvSimulationPageState();
}

class _CctvSimulationPageState extends State<CctvSimulationPage> {
  String _activeZone = 'Zone 4 - Public Transit Hub';
  bool _showWeaponBox = false;
  bool _showFightBox = false;
  bool _showPlateBox = false;

  final List<Map<String, dynamic>> _threatLogs = [
    {
      'time': '08:44:10',
      'type': 'License Plate Flagged (BA-2-PA 9801)',
      'zone': 'Zone 2 - Main Street',
      'status': 'DISPATCHED',
      'color': Colors.blue,
    },
    {
      'time': '08:42:15',
      'type': 'Weapon Threat Detected (Firearm)',
      'zone': 'Zone 4 - Transit Hub',
      'status': 'POLICE NOTIFIED',
      'color': const Color(0xFFDC2626),
    },
  ];

  void _triggerThreat(String threatType, Color color) {
    setState(() {
      if (threatType.contains('Weapon')) {
        _showWeaponBox = true;
      } else if (threatType.contains('Fight')) {
        _showFightBox = true;
      } else if (threatType.contains('Plate')) {
        _showPlateBox = true;
      }

      _threatLogs.insert(0, {
        'time': DateTime.now().toString().substring(11, 19),
        'type': threatType,
        'zone': _activeZone,
        'status': 'CRITICAL ALERT',
        'color': color,
      });
    });

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        backgroundColor: const Color(0xFF111827),
        content: Text('AI ALERT: $threatType in $_activeZone! Auto-dispatched.'),
      ),
    );
  }

  void _clearDetections() {
    setState(() {
      _showWeaponBox = false;
      _showFightBox = false;
      _showPlateBox = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF9FAFB),
      appBar: AppBar(
        backgroundColor: const Color(0xFFF9FAFB),
        title: const Text(
          'AI CCTV Telemetry Feed',
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: Color(0xFF111827)),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_rounded, color: Color(0xFF111827)),
            onPressed: _clearDetections,
            tooltip: 'Clear Detections',
          ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // Zone Selector Chips Bar
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: Row(
                  children: [
                    'Zone 4 - Public Transit Hub',
                    'Zone 1 - Central Park',
                    'Zone 2 - Main Plaza',
                  ].map((zone) {
                    final selected = _activeZone == zone;
                    return Padding(
                      padding: const EdgeInsets.only(right: 8),
                      child: ChoiceChip(
                        label: Text(zone),
                        selected: selected,
                        selectedColor: const Color(0xFF111827),
                        backgroundColor: Colors.white,
                        labelStyle: TextStyle(
                          color: selected ? Colors.white : const Color(0xFF374151),
                          fontWeight: FontWeight.bold,
                          fontSize: 12,
                        ),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(20),
                          side: BorderSide(color: selected ? const Color(0xFF111827) : const Color(0xFFE5E7EB)),
                        ),
                        onSelected: (val) {
                          if (val) setState(() => _activeZone = zone);
                        },
                      ),
                    );
                  }).toList(),
                ),
              ),
              const SizedBox(height: 16),

              // CCTV Live Video Viewport Container
              Container(
                height: 240,
                decoration: BoxDecoration(
                  color: Colors.black,
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: const Color(0xFFE5E7EB)),
                  image: const DecorationImage(
                    image: NetworkImage(
                      'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80',
                    ),
                    fit: BoxFit.cover,
                  ),
                ),
                child: Stack(
                  children: [
                    // Viewport Dark Overlay
                    Container(
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(13),
                        color: Colors.black.withValues(alpha: 0.25),
                      ),
                    ),

                    // CCTV HUD Header Overlay
                    Positioned(
                      top: 10,
                      left: 10,
                      right: 10,
                      child: Row(
                        children: [
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                            decoration: BoxDecoration(
                              color: const Color(0xFF111827).withValues(alpha: 0.85),
                              borderRadius: BorderRadius.circular(6),
                            ),
                            child: Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                const Icon(Icons.circle, color: Color(0xFFDC2626), size: 8),
                                const SizedBox(width: 6),
                                Text(
                                  _activeZone.toUpperCase(),
                                  style: const TextStyle(
                                    color: Colors.white,
                                    fontSize: 10,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          const Spacer(),
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                            decoration: BoxDecoration(
                              color: Colors.white.withValues(alpha: 0.25),
                              borderRadius: BorderRadius.circular(6),
                            ),
                            child: const Text(
                              'AI ANALYTICS ACTIVE',
                              style: TextStyle(color: Colors.white, fontSize: 9, fontWeight: FontWeight.bold),
                            ),
                          ),
                        ],
                      ),
                    ),

                    // AI Bounding Box Overlay 1: WEAPON
                    if (_showWeaponBox)
                      Positioned(
                        top: 60,
                        left: 60,
                        child: Container(
                          width: 130,
                          height: 90,
                          decoration: BoxDecoration(
                            border: Border.all(color: const Color(0xFFDC2626), width: 2),
                            color: const Color(0xFFDC2626).withValues(alpha: 0.2),
                          ),
                          child: Align(
                            alignment: Alignment.topLeft,
                            child: Container(
                              color: const Color(0xFFDC2626),
                              padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 2),
                              child: const Text(
                                'WEAPON DETECTED (98%)',
                                style: TextStyle(color: Colors.white, fontSize: 8, fontWeight: FontWeight.bold),
                              ),
                            ),
                          ),
                        ),
                      ),

                    // AI Bounding Box Overlay 2: FIGHT
                    if (_showFightBox)
                      Positioned(
                        top: 80,
                        right: 40,
                        child: Container(
                          width: 120,
                          height: 100,
                          decoration: BoxDecoration(
                            border: Border.all(color: Colors.amber, width: 2),
                            color: Colors.amber.withValues(alpha: 0.2),
                          ),
                          child: Align(
                            alignment: Alignment.topLeft,
                            child: Container(
                              color: Colors.amber,
                              padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 2),
                              child: const Text(
                                'ALTERCATION / FIGHT',
                                style: TextStyle(color: Colors.black, fontSize: 8, fontWeight: FontWeight.bold),
                              ),
                            ),
                          ),
                        ),
                      ),

                    // AI Bounding Box Overlay 3: LICENSE PLATE
                    if (_showPlateBox)
                      Positioned(
                        bottom: 24,
                        left: 30,
                        child: Container(
                          width: 130,
                          height: 44,
                          decoration: BoxDecoration(
                            border: Border.all(color: Colors.cyanAccent, width: 2),
                            color: Colors.cyan.withValues(alpha: 0.2),
                          ),
                          child: Align(
                            alignment: Alignment.topLeft,
                            child: Container(
                              color: Colors.cyanAccent,
                              padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 2),
                              child: const Text(
                                'PLATE: BA-2-PA 9801',
                                style: TextStyle(color: Colors.black, fontSize: 8, fontWeight: FontWeight.bold),
                              ),
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
              ),
              const SizedBox(height: 20),

              // AI Threat Simulation Controls Header
              const Text(
                'SIMULATE LIVE AI DETECTION (DEMO)',
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.bold,
                  letterSpacing: 0.8,
                  color: Color(0xFF6B7280),
                ),
              ),
              const SizedBox(height: 10),

              // Trigger Buttons Row
              Row(
                children: [
                  Expanded(
                    child: ElevatedButton(
                      onPressed: () => _triggerThreat('Weapon Threat (Firearm)', const Color(0xFFDC2626)),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: const Color(0xFFDC2626),
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(vertical: 12),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                      ),
                      child: const Text('Weapon', style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold)),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: ElevatedButton(
                      onPressed: () => _triggerThreat('Public Altercation / Fight', Colors.amber.shade800),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.amber.shade800,
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(vertical: 12),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                      ),
                      child: const Text('Fight', style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold)),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: ElevatedButton(
                      onPressed: () => _triggerThreat('Flagged Plate (BA-2-PA 9801)', const Color(0xFF111827)),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: const Color(0xFF111827),
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(vertical: 12),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                      ),
                      child: const Text('Plate', style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold)),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 24),

              // Live Agency Response Log Feed Header
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text(
                    'REAL-TIME AGENCY INCIDENT LOGS',
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.bold,
                      letterSpacing: 0.8,
                      color: Color(0xFF6B7280),
                    ),
                  ),
                  Text(
                    '${_threatLogs.length} Events',
                    style: const TextStyle(fontSize: 11, color: Color(0xFF6B7280)),
                  ),
                ],
              ),
              const SizedBox(height: 10),

              // Response Feed List
              ListView.builder(
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                itemCount: _threatLogs.length,
                itemBuilder: (context, index) {
                  final log = _threatLogs[index];
                  final logColor = log['color'] as Color;
                  return Container(
                    margin: const EdgeInsets.only(bottom: 8),
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(color: const Color(0xFFE5E7EB)),
                    ),
                    child: Row(
                      children: [
                        Container(
                          width: 4,
                          height: 36,
                          decoration: BoxDecoration(
                            color: logColor,
                            borderRadius: BorderRadius.circular(2),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                log['type'] as String,
                                style: const TextStyle(
                                  color: Color(0xFF111827),
                                  fontWeight: FontWeight.bold,
                                  fontSize: 13,
                                ),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                              ),
                              const SizedBox(height: 2),
                              Text(
                                '${log['zone']} • ${log['time']}',
                                style: const TextStyle(color: Color(0xFF6B7280), fontSize: 11),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(width: 8),
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                          decoration: BoxDecoration(
                            color: logColor.withValues(alpha: 0.12),
                            borderRadius: BorderRadius.circular(6),
                          ),
                          child: Text(
                            log['status'] as String,
                            style: TextStyle(
                              color: logColor == Colors.cyanAccent ? Colors.blue.shade900 : logColor,
                              fontWeight: FontWeight.bold,
                              fontSize: 9,
                            ),
                          ),
                        ),
                      ],
                    ),
                  );
                },
              ),
            ],
          ),
        ),
      ),
    );
  }
}
