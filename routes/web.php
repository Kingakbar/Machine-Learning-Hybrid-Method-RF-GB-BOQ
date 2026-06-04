<?php

use Illuminate\Support\Facades\Route;
use App\Http\Controllers\AuthController;
use App\Http\Controllers\BuatRabController;


Route::get('/login', [AuthController::class, 'loginForm'])->name('login');

Route::post('/login', [AuthController::class, 'login']);

Route::post('/logout', [AuthController::class, 'logout'])->name('logout');


Route::middleware('auth')->group(function () {

    Route::get('/rab/buat', [BuatRabController::class, 'buatRab'])->name('rab.buat');

    Route::post('/rab/input-proyek', [BuatRabController::class, 'handleProyekInput'])->name('rab.input-proyek');

    Route::post('/generate-boq', [BuatRabController::class, 'generate']);

    Route::get('/download-boq/{filename}', function ($filename) {
        $path = base_path('script/output/' . $filename);

        abort_if(!file_exists($path), 404);

        return response()->download($path);
    })->name('download.boq');
});


Route::get('/', function () {
    return redirect()->route('login');
});
