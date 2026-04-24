import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../data/models/session_log.dart';
import '../../data/repositories/session_repository.dart';

enum AnalyticsStatus {
  idle,
  loading,
  ready,
  error,
}

class AnalyticsState extends Equatable {
  final AnalyticsStatus status;
  final List<SessionLog> sessions;
  final String? errorMessage;

  const AnalyticsState({
    this.status = AnalyticsStatus.idle,
    this.sessions = const <SessionLog>[],
    this.errorMessage,
  });

  AnalyticsState copyWith({
    AnalyticsStatus? status,
    List<SessionLog>? sessions,
    String? errorMessage,
    bool clearErrorMessage = false,
  }) {
    return AnalyticsState(
      status: status ?? this.status,
      sessions: sessions ?? this.sessions,
      errorMessage:
      clearErrorMessage ? null : (errorMessage ?? this.errorMessage),
    );
  }

  @override
  List<Object?> get props => <Object?>[
    status,
    sessions,
    errorMessage,
  ];
}

class AnalyticsCubit extends Cubit<AnalyticsState> {
  final SessionRepository sessionRepository;

  AnalyticsCubit({
    required this.sessionRepository,
  }) : super(const AnalyticsState());

  Future<void> load() async {
    emit(
      state.copyWith(
        status: AnalyticsStatus.loading,
        clearErrorMessage: true,
      ),
    );

    try {
      final List<SessionLog> sessions =
      await sessionRepository.getAllSessions();

      emit(
        state.copyWith(
          status: AnalyticsStatus.ready,
          sessions: sessions,
          clearErrorMessage: true,
        ),
      );
    } catch (e) {
      emit(
        state.copyWith(
          status: AnalyticsStatus.error,
          errorMessage: e.toString(),
        ),
      );
    }
  }

  Future<void> refresh() async {
    await load();
  }
}