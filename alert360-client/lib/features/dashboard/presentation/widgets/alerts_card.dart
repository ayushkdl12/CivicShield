import 'package:flutter/material.dart';

class AlertsCard extends StatelessWidget {
  const AlertsCard({
    super.key,
    required this.colorScheme,
  });

  final ColorScheme colorScheme;

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFFE5E7EB)),
      ),
      child: Column(
        children: [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Row(
                  children: [
                    Icon(Icons.notifications_none_rounded, size: 16, color: Color(0xFF111827)),
                    SizedBox(width: 6),
                    Text(
                      'Live Agency Feed',
                      style: TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.bold,
                        color: Color(0xFF111827),
                      ),
                    ),
                  ],
                ),
                Text(
                  'REAL-TIME LOGS',
                  style: TextStyle(
                    fontSize: 9,
                    fontWeight: FontWeight.bold,
                    color: Colors.grey.shade600,
                    letterSpacing: 0.5,
                  ),
                ),
              ],
            ),
          ),
          const Divider(),
          const AlertItem(
            icon: Icons.error_outline_rounded,
            iconColor: Color(0xFFDC2626),
            title: 'Perimeter Alert Triggered',
            subtitle: 'Zone 4 Transit Station • 2m ago',
            tag: 'POLICE NOTIFIED',
          ),
          const Divider(),
          const AlertItem(
            icon: Icons.info_outline_rounded,
            iconColor: Color(0xFF111827),
            title: 'CCTV Unit 09 System Check',
            subtitle: 'Central Park North • 14m ago',
            tag: 'SYSTEM OK',
          ),
          const Divider(),
          const AlertItem(
            icon: Icons.check_circle_outline_rounded,
            iconColor: Colors.grey,
            title: 'Shift Log Completed',
            subtitle: 'Metropolitan Dispatch • 1h ago',
            tag: 'RESOLVED',
          ),
        ],
      ),
    );
  }
}

class AlertItem extends StatelessWidget {
  const AlertItem({
    super.key,
    required this.icon,
    required this.iconColor,
    required this.title,
    required this.subtitle,
    required this.tag,
  });

  final IconData icon;
  final Color iconColor;
  final String title;
  final String subtitle;
  final String tag;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      child: Row(
        children: [
          Icon(icon, color: iconColor, size: 16),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.bold,
                    color: Color(0xFF111827),
                  ),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                const SizedBox(height: 2),
                Text(
                  subtitle,
                  style: const TextStyle(
                    fontSize: 10,
                    color: Color(0xFF6B7280),
                  ),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ],
            ),
          ),
          const SizedBox(width: 6),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 3),
            decoration: BoxDecoration(
              color: const Color(0xFFF3F4F6),
              borderRadius: BorderRadius.circular(4),
            ),
            child: Text(
              tag,
              style: const TextStyle(
                fontSize: 8,
                fontWeight: FontWeight.w800,
                color: Color(0xFF374151),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
