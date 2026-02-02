I ran this to create a swap partition
sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile

there is this option to lock to max performance tho i didn't try it nor searched about how dangerous it is nor how to revert
sudo nvpmodel -m 0          # Puts Nano in 10W Max Performance mode
sudo jetson_clocks          # Locks CPU/GPU clocks at their maximum frequency