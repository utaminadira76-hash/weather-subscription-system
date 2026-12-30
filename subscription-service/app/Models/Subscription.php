<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Subscription extends Model
{
    protected $fillable = ['user_id', 'location_id', 'location_name', 'active'];
    protected $casts = ['active' => 'boolean'];
}