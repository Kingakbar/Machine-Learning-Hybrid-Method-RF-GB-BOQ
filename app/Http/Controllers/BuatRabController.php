<?php

namespace App\Http\Controllers;


use Illuminate\Http\Request;
use App\Http\Controllers\Controller;

class BuatRabController extends Controller
{

    public function buatRab()
    {
        return view('pages.buat_rab.buat_rab_form');
    }

    public function generate(Request $request)
    {
        $request->validate([
            'project_name'  => 'required|string',
            'jumlah_tangki' => 'required|integer|min:1',
            'kapasitas'     => 'required|integer|min:1'
        ]);

        $pythonPath = env(
            'PYTHON_PATH',
            'C:/laragon/bin/python/python-3.10/python.exe'
        );

        $scriptPath = base_path('script/generate_boq_tangki.py');

        $command = "\"$pythonPath\" \"$scriptPath\" "
            . escapeshellarg($request->project_name) . " "
            . intval($request->jumlah_tangki) . " "
            . intval($request->kapasitas) . " 2>&1";

        $output = shell_exec($command);

        if (!$output) {
            return back()->with('error', 'Python tidak mengembalikan output');
        }

        $result = json_decode(trim($output), true);

        if (!$result || $result['status'] !== 'success') {
            return back()->with('error', 'Gagal generate BOQ');
        }

        $filePath = $result['file'];

        if (!file_exists($filePath)) {
            return back()->with('error', 'File BOQ tidak ditemukan');
        }

        return redirect()
            ->back()
            ->with('success', 'BOQ berhasil dibuat')
            ->with('download', basename($filePath));
    }
}
