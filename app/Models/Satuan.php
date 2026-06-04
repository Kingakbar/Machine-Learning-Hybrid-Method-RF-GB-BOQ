<?php

namespace App\Models;

use App\Models\Material;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class Satuan extends Model
{
    use HasFactory;

    protected $table = 'satuan';
    protected $fillable = ['nama_satuan'];

    public function material()
    {
        return $this->hasMany(Material::class, 'satuan_id');
    }
}
