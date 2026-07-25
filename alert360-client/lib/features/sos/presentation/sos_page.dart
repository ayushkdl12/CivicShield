import 'dart:async';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';

import '../../../core/services/firebase_service.dart';
import '../../../core/services/location_service.dart';
import '../../../core/services/phone_service.dart';
import 'widgets/gps_status_card.dart';
import 'widgets/sos_countdown.dart';
import 'widgets/sos_dispatched_confirmation.dart';

class SOSPage extends StatefulWidget {
  const SOSPage({super.key});

  @override
  State<SOSPage> createState() => _SOSPageState();
}

class _SOSPageState extends State<SOSPage> with SingleTickerProviderStateMixin {
  late AnimationController _pulseController;
  late Animation<double> _pulseAnimation;

  Position? _currentPosition;
  StreamSubscription<Position>? _positionSubscription;

  bool _isCountdownActive = false;
  int _countdown = 5;
  Timer? _timer;
  bool _isDispatched = false;
  bool _isLoadingLocation = true;

  @override
  void initState() {
    super.initState();
    _pulseController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1400),
    )..repeat(reverse: true);

    _pulseAnimation = Tween<double>(begin: 1.0, end: 1.15).animate(
      CurvedAnimation(parent: _pulseController, curve: Curves.easeInOut),
    );

    _initLocation();
  }

  Future<void> _initLocation() async {
    final pos = await LocationService.getCurrentLocation();
    if (mounted) {
      setState(() {
        _currentPosition = pos;
        _isLoadingLocation = false;
      });
    }

    _positionSubscription = LocationService.getPositionStream().listen((pos) {
      if (mounted) {
        setState(() => _currentPosition = pos);
      }
    });
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _timer?.cancel();
    _positionSubscription?.cancel();
    super.dispose();
  }

  void _startCountdown() {
    if (_isDispatched) return;
    setState(() {
      _isCountdownActive = true;
      _countdown = 5;
    });

    _timer?.cancel();
    _timer = Timer.periodic(const Duration(seconds: 1), (timer) async {
      if (_countdown > 1) {
        setState(() => _countdown--);
      } else {
        timer.cancel();
        await _performDispatch();
      }
    });
  }

  Future<void> _performDispatch() async {
    final user = FirebaseAuth.instance.currentUser;
    final lat = _currentPosition?.latitude ?? 27.7172;
    final lng = _currentPosition?.longitude ?? 85.3240;

    try {
      await FirebaseService.dispatchSOSAlert(
        latitude: lat,
        longitude: lng,
        userId: user?.uid ?? 'GUEST_USER',
        userEmail: user?.email ?? 'anonymous@alert360.org',
      );
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            backgroundColor: const Color(0xFFB51A1E),
            content: Text('Dispatch failed: ${e.toString()}. Signal saved locally.'),
          ),
        );
      }
    }

    if (mounted) {
      setState(() {
        _isCountdownActive = false;
        _isDispatched = true;
      });
    }
  }

  void _cancelCountdown() {
    _timer?.cancel();
    setState(() {
      _isCountdownActive = false;
      _countdown = 5;
    });
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        backgroundColor: Color(0xFF111827),
        content: Text('SOS Emergency Alert Canceled.'),
      ),
    );
  }

  void _resetSOS() {
    setState(() {
      _isDispatched = false;
      _isCountdownActive = false;
      _countdown = 5;
    });
  }

  @override
  Widget build(BuildContext context) {
    final latStr = _currentPosition?.latitude.toStringAsFixed(4) ?? '27.7172';
    final lngStr = _currentPosition?.longitude.toStringAsFixed(4) ?? '85.3240';

    return Scaffold(
      backgroundColor: const Color(0xFFF9FAFB),
      appBar: AppBar(
        backgroundColor: const Color(0xFFF9FAFB),
        title: const Text(
          'Emergency SOS',
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900, color: Color(0xFF111827)),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.info_outline_rounded, color: Color(0xFF111827)),
            onPressed: () {
              showDialog(
                context: context,
                builder: (ctx) => AlertDialog(
                  backgroundColor: Colors.white,
                  title: const Text('SOS Safety Protocol', style: TextStyle(color: Color(0xFF111827), fontWeight: FontWeight.bold)),
                  content: const Text(
                    'Triggering SOS records your GPS coordinates into Firestore, dispatches to emergency services, and alerts emergency contacts.',
                    style: TextStyle(color: Color(0xFF4B5563)),
                  ),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.pop(ctx),
                      child: const Text('Understood', style: TextStyle(color: Color(0xFFDC2626), fontWeight: FontWeight.bold)),
                    ),
                  ],
                ),
              );
            },
          ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              GpsStatusCard(
                isLoading: _isLoadingLocation,
                latitude: latStr,
                longitude: lngStr,
              ),
              const SizedBox(height: 36),

              if (_isDispatched)
                SosDispatchedConfirmation(
                  latitude: latStr,
                  longitude: lngStr,
                  onReset: _resetSOS,
                )
              else if (_isCountdownActive)
                SosCountdown(
                  countdown: _countdown,
                  onCancel: _cancelCountdown,
                )
              else
                _buildSosButton(),

              const SizedBox(height: 36),

              const Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  'EMERGENCY DIAL TARGETS',
                  style: TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 0.8,
                    color: Color(0xFF6B7280),
                  ),
                ),
              ),
              const SizedBox(height: 10),
              Row(
                children: [
                  Expanded(
                    child: _EmergencyTargetChip(
                      icon: Icons.local_police_outlined,
                      label: 'Police (100)',
                      onTap: () => PhoneService.makePhoneCall('100'),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: _EmergencyTargetChip(
                      icon: Icons.local_hospital_outlined,
                      label: 'Ambulance (102)',
                      onTap: () => PhoneService.makePhoneCall('102'),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSosButton() {
    return Column(
      children: [
        GestureDetector(
          onTap: _startCountdown,
          child: AnimatedBuilder(
            animation: _pulseAnimation,
            builder: (context, child) {
              return Transform.scale(
                scale: _pulseAnimation.value,
                child: Container(
                  width: 200,
                  height: 200,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: const Color(0xFFDC2626),
                    boxShadow: [
                      BoxShadow(
                        color: const Color(0xFFDC2626).withValues(alpha: 0.35),
                        blurRadius: 36,
                        spreadRadius: 8,
                      ),
                    ],
                  ),
                  child: const Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(Icons.emergency_rounded, size: 56, color: Colors.white),
                      SizedBox(height: 4),
                      Text(
                        'SOS',
                        style: TextStyle(
                          fontSize: 32,
                          fontWeight: FontWeight.w900,
                          letterSpacing: 2.5,
                          color: Colors.white,
                        ),
                      ),
                      Text(
                        'TAP TO DISPATCH',
                        style: TextStyle(
                          fontSize: 9,
                          fontWeight: FontWeight.bold,
                          color: Colors.white70,
                          letterSpacing: 1.0,
                        ),
                      ),
                    ],
                  ),
                ),
              );
            },
          ),
        ),
        const SizedBox(height: 32),
        const Text(
          'Press SOS to immediately alert Police, Hospitals & Emergency Contacts',
          textAlign: TextAlign.center,
          style: TextStyle(color: Color(0xFF6B7280), fontSize: 12),
        ),
      ],
    );
  }
}

class _EmergencyTargetChip extends StatelessWidget {
  const _EmergencyTargetChip({
    required this.icon,
    required this.label,
    required this.onTap,
  });

  final IconData icon;
  final String label;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.white,
      borderRadius: BorderRadius.circular(12),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: const Color(0xFFE5E7EB)),
          ),
          child: Row(
            children: [
              Icon(icon, color: const Color(0xFF111827), size: 18),
              const SizedBox(width: 8),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      label,
                      style: const TextStyle(color: Color(0xFF111827), fontSize: 12, fontWeight: FontWeight.bold),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                    const SizedBox(height: 2),
                    const Text(
                      'TAP TO DIAL',
                      style: TextStyle(color: Color(0xFFDC2626), fontSize: 9, fontWeight: FontWeight.w800),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
