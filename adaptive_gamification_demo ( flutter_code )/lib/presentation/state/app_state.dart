import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

class AppState extends Equatable {
  final bool isOnboarded;

  const AppState({required this.isOnboarded});

  AppState copyWith({bool? isOnboarded}) {
    return AppState(isOnboarded: isOnboarded ?? this.isOnboarded);
  }

  @override
  List<Object?> get props => [isOnboarded];
}

class AppCubit extends Cubit<AppState> {
  AppCubit() : super(const AppState(isOnboarded: false));

  void completeOnboarding() => emit(state.copyWith(isOnboarded: true));

  void resetOnboarding() => emit(state.copyWith(isOnboarded: false));
}