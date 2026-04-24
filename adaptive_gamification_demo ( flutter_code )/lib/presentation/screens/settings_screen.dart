import 'package:adaptive_gamification/adaptive_gamification.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../core/config/constants.dart';
import '../../data/repositories/session_repository.dart';
import '../../integration/adaptive/engine_provider.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  bool _reloadingPolicy = false;
  bool _clearingSessions = false;

  @override
  Widget build(BuildContext context) {
    final SessionRepository sessionRepo = context.read<SessionRepository>();

    final bool libraryReady = EngineProvider.isReady;
    final AdaptiveGamificationLibrary? adaptiveLibrary =
        EngineProvider.libraryOrNull;

    final LoadedPolicy? loadedPolicy = adaptiveLibrary?.loadedPolicy;
    final PolicyMetadata? metadata = loadedPolicy?.metadata;

    final int policySize = loadedPolicy?.policySize ?? 0;
    final int trackedSessionCount = adaptiveLibrary?.trackedSessionCount ?? 0;

    return Scaffold(
      appBar: AppBar(title: const Text('Settings')),
      body: ListView(
        padding: const EdgeInsets.all(12),
        children: [
          _sectionTitle('Adaptive Gamification Library'),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Exported Policy Integration',
                    style: TextStyle(fontWeight: FontWeight.w800),
                  ),
                  const SizedBox(height: 8),
                  _infoLine('Policy Asset', AppConstants.policyAssetPath),
                  _infoLine(
                    'Library Ready',
                    libraryReady ? 'Yes' : 'No',
                  ),
                  _infoLine(
                    'Policy Loaded',
                    loadedPolicy != null ? 'Yes' : 'No',
                  ),
                  _infoLine('Indexed Policy Size', policySize.toString()),
                  _infoLine(
                    'Tracked Sessions',
                    trackedSessionCount.toString(),
                  ),
                  _infoLine(
                    'Format Version',
                    metadata?.formatVersion ?? '-',
                  ),
                  _infoLine(
                    'Policy Type',
                    metadata?.policyType ?? '-',
                  ),
                  _infoLine(
                    'Export Mode',
                    metadata?.exportMode ?? '-',
                  ),
                  _infoLine(
                    'State Dimensions',
                    metadata?.stateDimensionCount?.toString() ?? '-',
                  ),
                  _infoLine(
                    'Exported States',
                    metadata?.exportedStateCount?.toString() ?? '-',
                  ),
                  _infoLine(
                    'Action Count',
                    metadata?.actionCount?.toString() ?? '-',
                  ),
                  _infoLine(
                    'State Decimals',
                    metadata?.stateDecimals?.toString() ?? '-',
                  ),
                  _infoLine(
                    'Export Resolution',
                    metadata?.exportResolution?.toString() ?? '-',
                  ),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Expanded(
                        child: ElevatedButton.icon(
                          onPressed: _reloadingPolicy
                              ? null
                              : () async {
                            setState(() {
                              _reloadingPolicy = true;
                            });

                            try {
                              await EngineProvider.init(
                                policyAssetPath:
                                AppConstants.policyAssetPath,
                                forceReload: true,
                              );

                              if (!mounted) return;

                              ScaffoldMessenger.of(context).showSnackBar(
                                const SnackBar(
                                  content: Text(
                                    'Adaptive gamification library reloaded successfully',
                                  ),
                                ),
                              );

                              setState(() {});
                            } catch (error) {
                              if (!mounted) return;

                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text(
                                    'Failed to reload adaptive library: $error',
                                  ),
                                ),
                              );
                            } finally {
                              if (mounted) {
                                setState(() {
                                  _reloadingPolicy = false;
                                });
                              }
                            }
                          },
                          icon: _reloadingPolicy
                              ? const SizedBox(
                            width: 16,
                            height: 16,
                            child: CircularProgressIndicator(
                              strokeWidth: 2,
                            ),
                          )
                              : const Icon(Icons.refresh),
                          label: const Text('Reload Library Policy'),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          _sectionTitle('Session Data'),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Stored Demo Sessions',
                    style: TextStyle(fontWeight: FontWeight.w800),
                  ),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      Expanded(
                        child: OutlinedButton.icon(
                          onPressed: _clearingSessions
                              ? null
                              : () async {
                            setState(() {
                              _clearingSessions = true;
                            });

                            try {
                              await sessionRepo.clear();

                              if (!mounted) return;

                              ScaffoldMessenger.of(context).showSnackBar(
                                const SnackBar(
                                  content: Text('All sessions cleared'),
                                ),
                              );
                            } catch (error) {
                              if (!mounted) return;

                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text(
                                    'Failed to clear sessions: $error',
                                  ),
                                ),
                              );
                            } finally {
                              if (mounted) {
                                setState(() {
                                  _clearingSessions = false;
                                });
                              }
                            }
                          },
                          icon: _clearingSessions
                              ? const SizedBox(
                            width: 16,
                            height: 16,
                            child: CircularProgressIndicator(
                              strokeWidth: 2,
                            ),
                          )
                              : const Icon(Icons.delete_outline),
                          label: const Text('Reset Sessions'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Tip: After reset, open Analytics to verify that it shows “No sessions yet”.',
                    style: TextStyle(
                      color: Colors.white.withValues(alpha: 0.7),
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          _sectionTitle('App Info'),
          Card(
            child: Column(
              children: [
                ListTile(
                  leading: const Icon(Icons.info_outline),
                  title: const Text('Version'),
                  subtitle: Text(AppConstants.appVersion),
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.psychology_alt_outlined),
                  title: const Text('AdaptiveGamificationLibrary'),
                  subtitle: Text(
                    libraryReady
                        ? 'Initialized and ready for adaptive decision execution.'
                        : 'Not initialized.',
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Text(
                'This demo application validates integration of the reusable '
                    'adaptive_gamification Flutter library. The application loads '
                    'an exported adaptive policy, initializes AdaptiveGamificationLibrary, '
                    'and uses the library to support deterministic adaptive decisions, '
                    'recommendations, traces, and session-aware outputs. The primary '
                    'software artifact is the reusable library; this application is an '
                    'integration validation demo.',
                style: TextStyle(
                  color: Colors.white.withValues(alpha: 0.7),
                  height: 1.35,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _sectionTitle(String title) {
    return Padding(
      padding: const EdgeInsets.only(left: 4, bottom: 8),
      child: Text(
        title,
        style: const TextStyle(
          fontSize: 16,
          fontWeight: FontWeight.w900,
        ),
      ),
    );
  }

  Widget _infoLine(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 6),
      child: Text('$label: $value'),
    );
  }
}