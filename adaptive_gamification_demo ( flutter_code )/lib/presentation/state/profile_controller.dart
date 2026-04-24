import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../data/models/user_profile.dart';

class ProfileState extends Equatable {
  final UserProfile profile;

  const ProfileState({required this.profile});

  ProfileState copyWith({UserProfile? profile}) {
    return ProfileState(profile: profile ?? this.profile);
  }

  @override
  List<Object?> get props => [profile];
}

class ProfileCubit extends Cubit<ProfileState> {
  ProfileCubit()
      : super(
    ProfileState(
      profile: UserProfile.initial(
        id: 'demo_user',
        displayName: 'Demo Learner',
      ),
    ),
  );

  /// Call this after each answer
  void recordAnswer({
    required bool isCorrect,
    required int nextDifficultyIndex,
  }) {
    final p = state.profile;

    final newTotalAnswered = p.totalAnswered + 1;
    final newTotalCorrect = p.totalCorrect + (isCorrect ? 1 : 0);

    final newStreak = isCorrect ? (p.currentStreak + 1) : 0;

    emit(
      state.copyWith(
        profile: p.copyWith(
          totalAnswered: newTotalAnswered,
          totalCorrect: newTotalCorrect,
          currentDifficultyIndex: nextDifficultyIndex,
          currentStreak: newStreak,
        ),
      ),
    );
  }

  /// Optional helpers
  void resetProfile() {
    emit(
      state.copyWith(
        profile: UserProfile.initial(
          id: state.profile.id,
          displayName: state.profile.displayName,
        ),
      ),
    );
  }

  void setDisplayName(String name) {
    final p = state.profile;
    emit(
      state.copyWith(
        profile: UserProfile(
          id: p.id,
          displayName: name,
          totalAnswered: p.totalAnswered,
          totalCorrect: p.totalCorrect,
          currentDifficultyIndex: p.currentDifficultyIndex,
          currentStreak: p.currentStreak,
        ),
      ),
    );
  }
}