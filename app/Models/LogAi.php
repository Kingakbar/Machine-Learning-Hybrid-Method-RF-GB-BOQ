<?php

namespace App\Models;

use App\Models\Proyek;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class LogAi extends Model
{
    use HasFactory;

    protected $table = 'log_ai';

    protected $fillable = [
        'proyek_id',
        'jenis_model',
        'input_data',
        'output_data',
        'confidence',
        'status',
    ];

    protected $casts = [
        'input_data' => 'array',
        'output_data' => 'array',
    ];

    public function proyek()
    {
        return $this->belongsTo(Proyek::class, 'proyek_id');
    }
}
