/* -*- c++ -*- */
/*
 * Copyright 2025 Hans Trygve Rørlien.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_HANSMOD_SINKSIMULATED_H
#define INCLUDED_HANSMOD_SINKSIMULATED_H

#include <gnuradio/hansmod/api.h>
#include <gnuradio/sync_block.h>

namespace gr {
namespace hansmod {

/*!
 * \brief <+description of block+>
 * \ingroup hansmod
 *
 */
class HANSMOD_API SinkSimulated : virtual public gr::sync_block
{
public:
    typedef std::shared_ptr<SinkSimulated> sptr;

    /*!
     * \brief Return a shared_ptr to a new instance of hansmod::SinkSimulated.
     *
     * To avoid accidental use of raw pointers, hansmod::SinkSimulated's
     * constructor is in a private implementation
     * class. hansmod::SinkSimulated::make is the public interface for
     * creating new instances.
     */
    static sptr make();
};

} // namespace hansmod
} // namespace gr

#endif /* INCLUDED_HANSMOD_SINKSIMULATED_H */
