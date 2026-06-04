<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class OptimasiModel extends Model
{
    use HasFactory;

    // Nama tabel
    protected $table = 'optimasi_models';

    // Kolom yang bisa diisi massal
    protected $fillable = [
        'project_name',
        'file_path',
        'ai_parsed_data',
        'training_result',
        'status',
    ];

    // Cast JSON agar otomatis jadi array saat diambil
    protected $casts = [
        'ai_parsed_data' => 'array',
        'training_result' => 'array',
    ];
}
