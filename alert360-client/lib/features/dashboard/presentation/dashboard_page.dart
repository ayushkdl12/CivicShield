import 'package:flutter/material.dart';

import '../../../core/navigation/custom_page_route.dart';
import '../../cctv/presentation/cctv_simulation_page.dart';
import '../../incident/presentation/report_incident_page.dart';
import '../../profile/presentation/profile_page.dart';
import '../../record/presentation/stealth_record_page.dart';
import '../../sos/presentation/sos_page.dart';
import 'widgets/action_card.dart';
import 'widgets/alerts_card.dart';
import 'widgets/live_status_card.dart';

class DashboardPage extends StatefulWidget {
  const DashboardPage({super.key});

  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  int _currentIndex = 0;

  final List<Widget> _pages = const [
    _HomeContent(),
    CctvSimulationPage(),
    SOSPage(),
    StealthRecordPage(),
    ProfilePage(),
  ];

  @override
  Widget build(BuildContext context) {
    final isWide = MediaQuery.of(context).size.width >= 900;

    return Scaffold(
      body: _pages[_currentIndex],
      bottomNavigationBar: isWide
          ? null
          : Stack(
              clipBehavior: Clip.none,
              alignment: Alignment.topCenter,
              children: [
                BottomNavigationBar(
                  currentIndex: _currentIndex,
                  onTap: (index) {
                    setState(() => _currentIndex = index);
                  },
                  type: BottomNavigationBarType.fixed,
                  selectedItemColor: const Color(0xFFDC2626),
                  unselectedItemColor: const Color(0xFF6B7280),
                  backgroundColor: Colors.white,
                  elevation: 8,
                  showSelectedLabels: true,
                  showUnselectedLabels: true,
                  selectedLabelStyle: const TextStyle(fontSize: 11, fontWeight: FontWeight.bold),
                  unselectedLabelStyle: const TextStyle(fontSize: 11),
                  items: const [
                    BottomNavigationBarItem(icon: Icon(Icons.grid_view_rounded), label: 'Home'),
                    BottomNavigationBarItem(icon: Icon(Icons.videocam_outlined), label: 'CCTV Feed'),
                    BottomNavigationBarItem(
                      icon: SizedBox(width: 24, height: 24), // Placeholder for center SOS
                      label: 'SOS',
                    ),
                    BottomNavigationBarItem(icon: Icon(Icons.emergency_recording_outlined), label: 'Record'),
                    BottomNavigationBarItem(icon: Icon(Icons.person_outline_rounded), label: 'Profile'),
                  ],
                ),
                // Raised Glowing Center SOS Button
                Positioned(
                  top: -20,
                  child: GestureDetector(
                    onTap: () {
                      setState(() => _currentIndex = 2);
                    },
                    child: Container(
                      width: 54,
                      height: 54,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: const Color(0xFFDC2626),
                        boxShadow: [
                          BoxShadow(
                            color: const Color(0xFFDC2626).withValues(alpha: 0.4),
                            blurRadius: 12,
                            spreadRadius: 2,
                          ),
                        ],
                      ),
                      child: const Icon(
                        Icons.emergency_rounded,
                        color: Colors.white,
                        size: 28,
                      ),
                    ),
                  ),
                ),
              ],
            ),
    );
  }
}

class _HomeContent extends StatelessWidget {
  const _HomeContent();

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    final isWide = MediaQuery.of(context).size.width >= 900;

    return Scaffold(
      appBar: AppBar(
        title: const Row(
          children: [
            Icon(Icons.shield_rounded, color: Color(0xFFB51A1E), size: 24),
            SizedBox(width: 8),
            Text(
              'ALERT 360',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.w900,
                letterSpacing: 1.5,
                color: Color(0xFF000101),
              ),
            ),
          ],
        ),
        actions: isWide
            ? [
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 8),
                  child: TextButton(
                    onPressed: () {},
                    child: const Text('Home', style: TextStyle(fontWeight: FontWeight.w700, color: Color(0xFF000101))),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 8),
                  child: TextButton(
                    onPressed: () {},
                    child: Text('CCTV', style: TextStyle(fontWeight: FontWeight.w700, color: Colors.grey.shade700)),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 8),
                  child: TextButton(
                    onPressed: () {},
                    child: Text('Record', style: TextStyle(fontWeight: FontWeight.w700, color: Colors.grey.shade700)),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 8),
                  child: TextButton(
                    onPressed: () {},
                    child: Text('Profile', style: TextStyle(fontWeight: FontWeight.w700, color: Colors.grey.shade700)),
                  ),
                ),
                const SizedBox(width: 16),
              ]
            : [
                Container(
                  margin: const EdgeInsets.only(right: 16),
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                  decoration: BoxDecoration(
                    color: const Color(0xFFF3F4F6),
                    borderRadius: BorderRadius.circular(20),
                    border: Border.all(color: const Color(0xFFE5E7EB)),
                  ),
                  child: const Row(
                    children: [
                      Icon(Icons.my_location_rounded, size: 12, color: Color(0xFFDC2626)),
                      SizedBox(width: 6),
                      Text(
                        'KATHMANDU ZONE 4',
                        style: TextStyle(fontSize: 10, fontWeight: FontWeight.bold, color: Color(0xFF111827)),
                      ),
                    ],
                  ),
                ),
              ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  GestureDetector(
                onTap: () {
                  Navigator.push(context, CustomPageRoute(page: const CctvSimulationPage()));
                },
                child: LiveStatusCard(isWide: isWide),
              ),
              const SizedBox(height: 24),

              const Text(
                'SAFETY & REPORTING ACTIONS',
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.bold,
                  letterSpacing: 1.0,
                  color: Color(0xFF6B7280),
                ),
              ),
              const SizedBox(height: 10),

              ActionCard(
                icon: Icons.shield_moon_outlined,
                title: 'Report Incident',
                label: 'Protected',
                description: 'File protected domestic violence or child abuse reports directly to social security.',
                onTap: () {
                  Navigator.push(context, CustomPageRoute(page: const ReportIncidentPage()));
                },
              ),
              const SizedBox(height: 10),
              ActionCard(
                icon: Icons.emergency_recording_outlined,
                title: 'Stealth Video Record & Send',
                label: 'Direct Stream',
                description: 'Initiate stealth recording with dimmed screen to transmit live video to control center.',
                onTap: () {
                  Navigator.push(context, CustomPageRoute(page: const StealthRecordPage()));
                },
              ),
              const SizedBox(height: 10),
              ActionCard(
                icon: Icons.videocam_outlined,
                title: 'AI CCTV Feed Viewer',
                label: 'AI Detection',
                description: 'View live AI bounding box detections (weapons, fights, license plates) across public zones.',
                onTap: () {
                  Navigator.push(context, CustomPageRoute(page: const CctvSimulationPage()));
                },
              ),

              const SizedBox(height: 24),

              GestureDetector(
                onTap: () {
                  Navigator.push(context, CustomPageRoute(page: const CctvSimulationPage()));
                },
                child: AlertsCard(colorScheme: colorScheme),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
